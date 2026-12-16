import{o as Dt}from"./c-Y7OBYBJS.js";import{a as te,b as Se}from"./c-PJHBESGR.js";import{a as Ut}from"./c-GS4EVHHI.js";import{a as Te}from"./c-OAQ6VBKT.js";import{fc as dt}from"./c-DKMUS337.js";import{g as xt}from"./c-W57IC5BR.js";var B={WC_NAME_SUFFIX:".reown.id",WC_NAME_SUFFIX_LEGACY:".wcn.id",BLOCKCHAIN_API_RPC_URL:"https://rpc.walletconnect.org",PULSE_API_URL:"https://pulse.walletconnect.org",W3M_API_URL:"https://api.web3modal.org",CONNECTOR_ID:{WALLET_CONNECT:"walletConnect",INJECTED:"injected",WALLET_STANDARD:"announced",COINBASE:"coinbaseWallet",COINBASE_SDK:"coinbaseWalletSDK",SAFE:"safe",LEDGER:"ledger",OKX:"okx",EIP6963:"eip6963",AUTH:"ID_AUTH"},CONNECTOR_NAMES:{AUTH:"Auth"},AUTH_CONNECTOR_SUPPORTED_CHAINS:["eip155","solana"],LIMITS:{PENDING_TRANSACTIONS:99},CHAIN:{EVM:"eip155",SOLANA:"solana",POLKADOT:"polkadot",BITCOIN:"bip122"},CHAIN_NAME_MAP:{eip155:"EVM Networks",solana:"Solana",polkadot:"Polkadot",bip122:"Bitcoin",cosmos:"Cosmos"},ADAPTER_TYPES:{BITCOIN:"bitcoin",SOLANA:"solana",WAGMI:"wagmi",ETHERS:"ethers",ETHERS5:"ethers5"},USDT_CONTRACT_ADDRESSES:["0xdac17f958d2ee523a2206206994597c13d831ec7","0xc2132d05d31c914a87c6611c10748aeb04b58e8f","0x9702230a8ea53601f5cd2dc00fdbc13d4df4a8c7","0x919C1c267BC06a7039e03fcc2eF738525769109c","0x48065fbBE25f71C9282ddf5e1cD6D6A887483D5e","0x55d398326f99059fF775485246999027B3197955","0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9"],HTTP_STATUS_CODES:{SERVICE_UNAVAILABLE:503,FORBIDDEN:403},UNSUPPORTED_NETWORK_NAME:"Unknown Network",SECURE_SITE_SDK_ORIGIN:(typeof process<"u"&&typeof process.env<"u"?process.env.NEXT_PUBLIC_SECURE_SITE_ORIGIN:void 0)||"https://secure.walletconnect.org"};var Xe={caipNetworkIdToNumber(e){return e?Number(e.split(":")[1]):void 0},parseEvmChainId(e){return typeof e=="string"?this.caipNetworkIdToNumber(e):e},getNetworksByNamespace(e,t){return e?.filter(r=>r.chainNamespace===t)||[]},getFirstNetworkByNamespace(e,t){return this.getNetworksByNamespace(e,t)[0]},getNetworkNameByCaipNetworkId(e,t){if(!t)return;let r=e.find(o=>o.caipNetworkId===t);if(r)return r.name;let[n]=t.split(":");return B.CHAIN_NAME_MAP?.[n]||void 0}};var Je={bigNumber(e){return e?new Te(e):new Te(0)},multiply(e,t){if(e===void 0||t===void 0)return new Te(0);let r=new Te(e),n=new Te(t);return r.times(n)},formatNumberToLocalString(e,t=2){return e===void 0?"0.00":typeof e=="number"?e.toLocaleString("en-US",{maximumFractionDigits:t,minimumFractionDigits:t}):parseFloat(e).toLocaleString("en-US",{maximumFractionDigits:t,minimumFractionDigits:t})},parseLocalStringToNumber(e){return e===void 0?0:parseFloat(e.replace(/,/gu,""))}};var mt=[{type:"function",name:"transfer",stateMutability:"nonpayable",inputs:[{name:"_to",type:"address"},{name:"_value",type:"uint256"}],outputs:[{name:"",type:"bool"}]},{type:"function",name:"transferFrom",stateMutability:"nonpayable",inputs:[{name:"_from",type:"address"},{name:"_to",type:"address"},{name:"_value",type:"uint256"}],outputs:[{name:"",type:"bool"}]}];var ht=[{type:"function",name:"approve",stateMutability:"nonpayable",inputs:[{name:"spender",type:"address"},{name:"amount",type:"uint256"}],outputs:[{type:"bool"}]}];var ft=[{type:"function",name:"transfer",stateMutability:"nonpayable",inputs:[{name:"recipient",type:"address"},{name:"amount",type:"uint256"}],outputs:[]},{type:"function",name:"transferFrom",stateMutability:"nonpayable",inputs:[{name:"sender",type:"address"},{name:"recipient",type:"address"},{name:"amount",type:"uint256"}],outputs:[{name:"",type:"bool"}]}];var Qe={getERC20Abi:e=>B.USDT_CONTRACT_ADDRESSES.includes(e)?ft:mt,getSwapAbi:()=>ht};var Mt={validateCaipAddress(e){if(e.split(":")?.length!==3)throw new Error("Invalid CAIP Address");return e},parseCaipAddress(e){let t=e.split(":");if(t.length!==3)throw new Error(`Invalid CAIP-10 address: ${e}`);let[r,n,o]=t;if(!r||!n||!o)throw new Error(`Invalid CAIP-10 address: ${e}`);return{chainNamespace:r,chainId:n,address:o}},parseCaipNetworkId(e){let t=e.split(":");if(t.length!==2)throw new Error(`Invalid CAIP-2 network id: ${e}`);let[r,n]=t;if(!r||!n)throw new Error(`Invalid CAIP-2 network id: ${e}`);return{chainNamespace:r,chainId:n}}};var y={WALLET_ID:"@appkit/wallet_id",WALLET_NAME:"@appkit/wallet_name",SOLANA_WALLET:"@appkit/solana_wallet",SOLANA_CAIP_CHAIN:"@appkit/solana_caip_chain",ACTIVE_CAIP_NETWORK_ID:"@appkit/active_caip_network_id",CONNECTED_SOCIAL:"@appkit/connected_social",CONNECTED_SOCIAL_USERNAME:"@appkit-wallet/SOCIAL_USERNAME",RECENT_WALLETS:"@appkit/recent_wallets",DEEPLINK_CHOICE:"WALLETCONNECT_DEEPLINK_CHOICE",ACTIVE_NAMESPACE:"@appkit/active_namespace",CONNECTED_NAMESPACES:"@appkit/connected_namespaces",CONNECTION_STATUS:"@appkit/connection_status",SIWX_AUTH_TOKEN:"@appkit/siwx-auth-token",SIWX_NONCE_TOKEN:"@appkit/siwx-nonce-token",TELEGRAM_SOCIAL_PROVIDER:"@appkit/social_provider",NATIVE_BALANCE_CACHE:"@appkit/native_balance_cache",PORTFOLIO_CACHE:"@appkit/portfolio_cache",ENS_CACHE:"@appkit/ens_cache",IDENTITY_CACHE:"@appkit/identity_cache",PREFERRED_ACCOUNT_TYPES:"@appkit/preferred_account_types",CONNECTIONS:"@appkit/connections"};function Me(e){if(!e)throw new Error("Namespace is required for CONNECTED_CONNECTOR_ID");return`@appkit/${e}:connected_connector_id`}var b={setItem(e,t){ye()&&t!==void 0&&localStorage.setItem(e,t)},getItem(e){if(ye())return localStorage.getItem(e)||void 0},removeItem(e){ye()&&localStorage.removeItem(e)},clear(){ye()&&localStorage.clear()}};function ye(){return typeof window<"u"&&typeof localStorage<"u"}function re(e,t){return t==="light"?{"--w3m-accent":e?.["--w3m-accent"]||"hsla(231, 100%, 70%, 1)","--w3m-background":"#fff"}:{"--w3m-accent":e?.["--w3m-accent"]||"hsla(230, 100%, 67%, 1)","--w3m-background":"#121313"}}var m={cacheExpiry:{portfolio:3e4,nativeBalance:3e4,ens:3e5,identity:3e5},isCacheExpired(e,t){return Date.now()-e>t},getActiveNetworkProps(){let e=m.getActiveNamespace(),t=m.getActiveCaipNetworkId(),r=t?t.split(":")[1]:void 0,n=r?isNaN(Number(r))?r:Number(r):void 0;return{namespace:e,caipNetworkId:t,chainId:n}},setWalletConnectDeepLink({name:e,href:t}){try{b.setItem(y.DEEPLINK_CHOICE,JSON.stringify({href:t,name:e}))}catch{console.info("Unable to set WalletConnect deep link")}},getWalletConnectDeepLink(){try{let e=b.getItem(y.DEEPLINK_CHOICE);if(e)return JSON.parse(e)}catch{console.info("Unable to get WalletConnect deep link")}},deleteWalletConnectDeepLink(){try{b.removeItem(y.DEEPLINK_CHOICE)}catch{console.info("Unable to delete WalletConnect deep link")}},setActiveNamespace(e){try{b.setItem(y.ACTIVE_NAMESPACE,e)}catch{console.info("Unable to set active namespace")}},setActiveCaipNetworkId(e){try{b.setItem(y.ACTIVE_CAIP_NETWORK_ID,e),m.setActiveNamespace(e.split(":")[0])}catch{console.info("Unable to set active caip network id")}},getActiveCaipNetworkId(){try{return b.getItem(y.ACTIVE_CAIP_NETWORK_ID)}catch{console.info("Unable to get active caip network id");return}},deleteActiveCaipNetworkId(){try{b.removeItem(y.ACTIVE_CAIP_NETWORK_ID)}catch{console.info("Unable to delete active caip network id")}},deleteConnectedConnectorId(e){try{let t=Me(e);b.removeItem(t)}catch{console.info("Unable to delete connected connector id")}},setAppKitRecent(e){try{let t=m.getRecentWallets();t.find(n=>n.id===e.id)||(t.unshift(e),t.length>2&&t.pop(),b.setItem(y.RECENT_WALLETS,JSON.stringify(t)))}catch{console.info("Unable to set AppKit recent")}},getRecentWallets(){try{let e=b.getItem(y.RECENT_WALLETS);return e?JSON.parse(e):[]}catch{console.info("Unable to get AppKit recent")}return[]},setConnectedConnectorId(e,t){try{let r=Me(e);b.setItem(r,t)}catch{console.info("Unable to set Connected Connector Id")}},getActiveNamespace(){try{return b.getItem(y.ACTIVE_NAMESPACE)}catch{console.info("Unable to get active namespace")}},getConnectedConnectorId(e){if(e)try{let t=Me(e);return b.getItem(t)}catch{console.info("Unable to get connected connector id in namespace ",e)}},setConnectedSocialProvider(e){try{b.setItem(y.CONNECTED_SOCIAL,e)}catch{console.info("Unable to set connected social provider")}},getConnectedSocialProvider(){try{return b.getItem(y.CONNECTED_SOCIAL)}catch{console.info("Unable to get connected social provider")}},deleteConnectedSocialProvider(){try{b.removeItem(y.CONNECTED_SOCIAL)}catch{console.info("Unable to delete connected social provider")}},getConnectedSocialUsername(){try{return b.getItem(y.CONNECTED_SOCIAL_USERNAME)}catch{console.info("Unable to get connected social username")}},getStoredActiveCaipNetworkId(){return b.getItem(y.ACTIVE_CAIP_NETWORK_ID)?.split(":")?.[1]},setConnectionStatus(e){try{b.setItem(y.CONNECTION_STATUS,e)}catch{console.info("Unable to set connection status")}},getConnectionStatus(){try{return b.getItem(y.CONNECTION_STATUS)}catch{return}},getConnectedNamespaces(){try{let e=b.getItem(y.CONNECTED_NAMESPACES);return e?.length?e.split(","):[]}catch{return[]}},setConnectedNamespaces(e){try{let t=Array.from(new Set(e));b.setItem(y.CONNECTED_NAMESPACES,t.join(","))}catch{console.info("Unable to set namespaces in storage")}},addConnectedNamespace(e){try{let t=m.getConnectedNamespaces();t.includes(e)||(t.push(e),m.setConnectedNamespaces(t))}catch{console.info("Unable to add connected namespace")}},removeConnectedNamespace(e){try{let t=m.getConnectedNamespaces(),r=t.indexOf(e);r>-1&&(t.splice(r,1),m.setConnectedNamespaces(t))}catch{console.info("Unable to remove connected namespace")}},getTelegramSocialProvider(){try{return b.getItem(y.TELEGRAM_SOCIAL_PROVIDER)}catch{return console.info("Unable to get telegram social provider"),null}},setTelegramSocialProvider(e){try{b.setItem(y.TELEGRAM_SOCIAL_PROVIDER,e)}catch{console.info("Unable to set telegram social provider")}},removeTelegramSocialProvider(){try{b.removeItem(y.TELEGRAM_SOCIAL_PROVIDER)}catch{console.info("Unable to remove telegram social provider")}},getBalanceCache(){let e={};try{let t=b.getItem(y.PORTFOLIO_CACHE);e=t?JSON.parse(t):{}}catch{console.info("Unable to get balance cache")}return e},removeAddressFromBalanceCache(e){try{let t=m.getBalanceCache();b.setItem(y.PORTFOLIO_CACHE,JSON.stringify({...t,[e]:void 0}))}catch{console.info("Unable to remove address from balance cache",e)}},getBalanceCacheForCaipAddress(e){try{let r=m.getBalanceCache()[e];if(r&&!this.isCacheExpired(r.timestamp,this.cacheExpiry.portfolio))return r.balance;m.removeAddressFromBalanceCache(e)}catch{console.info("Unable to get balance cache for address",e)}},updateBalanceCache(e){try{let t=m.getBalanceCache();t[e.caipAddress]=e,b.setItem(y.PORTFOLIO_CACHE,JSON.stringify(t))}catch{console.info("Unable to update balance cache",e)}},getNativeBalanceCache(){let e={};try{let t=b.getItem(y.NATIVE_BALANCE_CACHE);e=t?JSON.parse(t):{}}catch{console.info("Unable to get balance cache")}return e},removeAddressFromNativeBalanceCache(e){try{let t=m.getBalanceCache();b.setItem(y.NATIVE_BALANCE_CACHE,JSON.stringify({...t,[e]:void 0}))}catch{console.info("Unable to remove address from balance cache",e)}},getNativeBalanceCacheForCaipAddress(e){try{let r=m.getNativeBalanceCache()[e];if(r&&!this.isCacheExpired(r.timestamp,this.cacheExpiry.nativeBalance))return r;console.info("Discarding cache for address",e),m.removeAddressFromBalanceCache(e)}catch{console.info("Unable to get balance cache for address",e)}},updateNativeBalanceCache(e){try{let t=m.getNativeBalanceCache();t[e.caipAddress]=e,b.setItem(y.NATIVE_BALANCE_CACHE,JSON.stringify(t))}catch{console.info("Unable to update balance cache",e)}},getEnsCache(){let e={};try{let t=b.getItem(y.ENS_CACHE);e=t?JSON.parse(t):{}}catch{console.info("Unable to get ens name cache")}return e},getEnsFromCacheForAddress(e){try{let r=m.getEnsCache()[e];if(r&&!this.isCacheExpired(r.timestamp,this.cacheExpiry.ens))return r.ens;m.removeEnsFromCache(e)}catch{console.info("Unable to get ens name from cache",e)}},updateEnsCache(e){try{let t=m.getEnsCache();t[e.address]=e,b.setItem(y.ENS_CACHE,JSON.stringify(t))}catch{console.info("Unable to update ens name cache",e)}},removeEnsFromCache(e){try{let t=m.getEnsCache();b.setItem(y.ENS_CACHE,JSON.stringify({...t,[e]:void 0}))}catch{console.info("Unable to remove ens name from cache",e)}},getIdentityCache(){let e={};try{let t=b.getItem(y.IDENTITY_CACHE);e=t?JSON.parse(t):{}}catch{console.info("Unable to get identity cache")}return e},getIdentityFromCacheForAddress(e){try{let r=m.getIdentityCache()[e];if(r&&!this.isCacheExpired(r.timestamp,this.cacheExpiry.identity))return r.identity;m.removeIdentityFromCache(e)}catch{console.info("Unable to get identity from cache",e)}},updateIdentityCache(e){try{let t=m.getIdentityCache();t[e.address]={identity:e.identity,timestamp:e.timestamp},b.setItem(y.IDENTITY_CACHE,JSON.stringify(t))}catch{console.info("Unable to update identity cache",e)}},removeIdentityFromCache(e){try{let t=m.getIdentityCache();b.setItem(y.IDENTITY_CACHE,JSON.stringify({...t,[e]:void 0}))}catch{console.info("Unable to remove identity from cache",e)}},clearAddressCache(){try{b.removeItem(y.PORTFOLIO_CACHE),b.removeItem(y.NATIVE_BALANCE_CACHE),b.removeItem(y.ENS_CACHE),b.removeItem(y.IDENTITY_CACHE)}catch{console.info("Unable to clear address cache")}},setPreferredAccountTypes(e){try{b.setItem(y.PREFERRED_ACCOUNT_TYPES,JSON.stringify(e))}catch{console.info("Unable to set preferred account types",e)}},getPreferredAccountTypes(){try{let e=b.getItem(y.PREFERRED_ACCOUNT_TYPES);return e?JSON.parse(e):{}}catch{console.info("Unable to get preferred account types")}return{}},setConnections(e,t){try{let r={...m.getConnections(),[t]:e};b.setItem(y.CONNECTIONS,JSON.stringify(r))}catch(r){console.error("Unable to sync connections to storage",r)}},getConnections(){try{let e=b.getItem(y.CONNECTIONS);return e?JSON.parse(e):{}}catch(e){return console.error("Unable to get connections from storage",e),{}}}};var Ze=(typeof process<"u"&&typeof process.env<"u"?process.env.NEXT_PUBLIC_SECURE_SITE_ORIGIN:void 0)||"https://secure.walletconnect.org",et=[{label:"Coinbase",name:"coinbase",feeRange:"1-2%",url:"",supportedChains:["eip155"]},{label:"Meld.io",name:"meld",feeRange:"1-2%",url:"https://meldcrypto.com",supportedChains:["eip155","solana"]}],wt="WXETMuFUQmqqybHuRkSgxv:25B8LJHSfpG6LVjR2ytU5Cwh7Z4Sch2ocoU",q={FOUR_MINUTES_MS:24e4,TEN_SEC_MS:1e4,FIVE_SEC_MS:5e3,THREE_SEC_MS:3e3,ONE_SEC_MS:1e3,SECURE_SITE:Ze,SECURE_SITE_DASHBOARD:`${Ze}/dashboard`,SECURE_SITE_FAVICON:`${Ze}/images/favicon.png`,RESTRICTED_TIMEZONES:["ASIA/SHANGHAI","ASIA/URUMQI","ASIA/CHONGQING","ASIA/HARBIN","ASIA/KASHGAR","ASIA/MACAU","ASIA/HONG_KONG","ASIA/MACAO","ASIA/BEIJING","ASIA/HARBIN"],WC_COINBASE_PAY_SDK_CHAINS:["ethereum","arbitrum","polygon","berachain","avalanche-c-chain","optimism","celo","base"],WC_COINBASE_PAY_SDK_FALLBACK_CHAIN:"ethereum",WC_COINBASE_PAY_SDK_CHAIN_NAME_MAP:{Ethereum:"ethereum","Arbitrum One":"arbitrum",Polygon:"polygon",Berachain:"berachain",Avalanche:"avalanche-c-chain","OP Mainnet":"optimism",Celo:"celo",Base:"base"},WC_COINBASE_ONRAMP_APP_ID:"bf18c88d-495a-463b-b249-0b9d3656cf5e",SWAP_SUGGESTED_TOKENS:["ETH","UNI","1INCH","AAVE","SOL","ADA","AVAX","DOT","LINK","NITRO","GAIA","MILK","TRX","NEAR","GNO","WBTC","DAI","WETH","USDC","USDT","ARB","BAL","BICO","CRV","ENS","MATIC","OP"],SWAP_POPULAR_TOKENS:["ETH","UNI","1INCH","AAVE","SOL","ADA","AVAX","DOT","LINK","NITRO","GAIA","MILK","TRX","NEAR","GNO","WBTC","DAI","WETH","USDC","USDT","ARB","BAL","BICO","CRV","ENS","MATIC","OP","METAL","DAI","CHAMP","WOLF","SALE","BAL","BUSD","MUST","BTCpx","ROUTE","HEX","WELT","amDAI","VSQ","VISION","AURUM","pSP","SNX","VC","LINK","CHP","amUSDT","SPHERE","FOX","GIDDY","GFC","OMEN","OX_OLD","DE","WNT"],BALANCE_SUPPORTED_CHAINS:["eip155","solana"],SWAP_SUPPORTED_NETWORKS:["eip155:1","eip155:42161","eip155:10","eip155:324","eip155:8453","eip155:56","eip155:137","eip155:100","eip155:43114","eip155:250","eip155:8217","eip155:1313161554"],NAMES_SUPPORTED_CHAIN_NAMESPACES:["eip155"],ONRAMP_SUPPORTED_CHAIN_NAMESPACES:["eip155","solana"],ACTIVITY_ENABLED_CHAIN_NAMESPACES:["eip155"],NATIVE_TOKEN_ADDRESS:{eip155:"0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",solana:"So11111111111111111111111111111111111111111",polkadot:"0x",bip122:"0x",cosmos:"0x"},CONVERT_SLIPPAGE_TOLERANCE:1,CONNECT_LABELS:{MOBILE:"Open and continue in the wallet app",WEB:"Open and continue in the wallet app"},SEND_SUPPORTED_NAMESPACES:["eip155","solana"],DEFAULT_REMOTE_FEATURES:{swaps:["1inch"],onramp:["coinbase","meld"],email:!0,socials:["google","x","discord","farcaster","github","apple","facebook"],activity:!0,reownBranding:!0},DEFAULT_REMOTE_FEATURES_DISABLED:{email:!1,socials:!1,swaps:!1,onramp:!1,activity:!1,reownBranding:!1},DEFAULT_FEATURES:{receive:!0,send:!0,emailShowWallets:!0,connectorTypeOrder:["walletConnect","recent","injected","featured","custom","external","recommended"],analytics:!0,allWallets:!0,legalCheckbox:!1,smartSessions:!1,collapseWallets:!1,walletFeaturesOrder:["onramp","swaps","receive","send"],connectMethodsOrder:void 0,pay:!1},DEFAULT_SOCIALS:["google","x","farcaster","discord","apple","github","facebook"],DEFAULT_ACCOUNT_TYPES:{bip122:"payment",eip155:"smartAccount",polkadot:"eoa",solana:"eoa"},ADAPTER_TYPES:{UNIVERSAL:"universal",SOLANA:"solana",WAGMI:"wagmi",ETHERS:"ethers",ETHERS5:"ethers5",BITCOIN:"bitcoin"}};var g={isMobile(){return this.isClient()?!!(typeof window?.matchMedia=="function"&&window?.matchMedia("(pointer:coarse)")?.matches||/Android|webOS|iPhone|iPad|iPod|BlackBerry|Opera Mini/u.test(navigator.userAgent)):!1},checkCaipNetwork(e,t=""){return e?.caipNetworkId.toLocaleLowerCase().includes(t.toLowerCase())},isAndroid(){if(!this.isMobile())return!1;let e=window?.navigator.userAgent.toLowerCase();return g.isMobile()&&e.includes("android")},isIos(){if(!this.isMobile())return!1;let e=window?.navigator.userAgent.toLowerCase();return e.includes("iphone")||e.includes("ipad")},isSafari(){return this.isClient()?(window?.navigator.userAgent.toLowerCase()).includes("safari"):!1},isClient(){return typeof window<"u"},isPairingExpired(e){return e?e-Date.now()<=q.TEN_SEC_MS:!0},isAllowedRetry(e,t=q.ONE_SEC_MS){return Date.now()-e>=t},copyToClopboard(e){navigator.clipboard.writeText(e)},isIframe(){try{return window?.self!==window?.top}catch{return!1}},isSafeApp(){if(g.isClient()&&window.self!==window.top)try{let e=window?.location?.ancestorOrigins?.[0],t="https://app.safe.global";if(e){let r=new URL(e),n=new URL(t);return r.hostname===n.hostname}}catch{return!1}return!1},getPairingExpiry(){return Date.now()+q.FOUR_MINUTES_MS},getNetworkId(e){return e?.split(":")[1]},getPlainAddress(e){return e?.split(":")[2]},async wait(e){return new Promise(t=>{setTimeout(t,e)})},debounce(e,t=500){let r;return(...n)=>{function o(){e(...n)}r&&clearTimeout(r),r=setTimeout(o,t)}},isHttpUrl(e){return e.startsWith("http://")||e.startsWith("https://")},formatNativeUrl(e,t,r=null){if(g.isHttpUrl(e))return this.formatUniversalUrl(e,t);let n=e,o=r;n.includes("://")||(n=e.replaceAll("/","").replaceAll(":",""),n=`${n}://`),n.endsWith("/")||(n=`${n}/`),o&&!o?.endsWith("/")&&(o=`${o}/`),this.isTelegram()&&this.isAndroid()&&(t=encodeURIComponent(t));let a=encodeURIComponent(t);return{redirect:`${n}wc?uri=${a}`,redirectUniversalLink:o?`${o}wc?uri=${a}`:void 0,href:n}},formatUniversalUrl(e,t){if(!g.isHttpUrl(e))return this.formatNativeUrl(e,t);let r=e;r.endsWith("/")||(r=`${r}/`);let n=encodeURIComponent(t);return{redirect:`${r}wc?uri=${n}`,href:r}},getOpenTargetForPlatform(e){return e==="popupWindow"?e:this.isTelegram()?m.getTelegramSocialProvider()?"_top":"_blank":e},openHref(e,t,r){window?.open(e,this.getOpenTargetForPlatform(t),r||"noreferrer noopener")},returnOpenHref(e,t,r){return window?.open(e,this.getOpenTargetForPlatform(t),r||"noreferrer noopener")},isTelegram(){return typeof window<"u"&&(!!window.TelegramWebviewProxy||!!window.Telegram||!!window.TelegramWebviewProxyProto)},isPWA(){if(typeof window>"u")return!1;let e=window.matchMedia?.("(display-mode: standalone)")?.matches,t=window?.navigator?.standalone;return!!(e||t)},async preloadImage(e){let t=new Promise((r,n)=>{let o=new Image;o.onload=r,o.onerror=n,o.crossOrigin="anonymous",o.src=e});return Promise.race([t,g.wait(2e3)])},formatBalance(e,t){let r="0.000";if(typeof e=="string"){let n=Number(e);if(n){let o=Math.floor(n*1e3)/1e3;o&&(r=o.toString())}}return`${r}${t?` ${t}`:""}`},formatBalance2(e,t){let r;if(e==="0")r="0";else if(typeof e=="string"){let n=Number(e);n&&(r=n.toString().match(/^-?\d+(?:\.\d{0,3})?/u)?.[0])}return{value:r??"0",rest:r==="0"?"000":"",symbol:t}},getApiUrl(){return B.W3M_API_URL},getBlockchainApiUrl(){return B.BLOCKCHAIN_API_RPC_URL},getAnalyticsUrl(){return B.PULSE_API_URL},getUUID(){return crypto?.randomUUID?crypto.randomUUID():"xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/gu,e=>{let t=Math.random()*16|0;return(e==="x"?t:t&3|8).toString(16)})},parseError(e){return typeof e=="string"?e:typeof e?.issues?.[0]?.message=="string"?e.issues[0].message:e instanceof Error?e.message:"Unknown error"},sortRequestedNetworks(e,t=[]){let r={};return t&&e&&(e.forEach((n,o)=>{r[n]=o}),t.sort((n,o)=>{let a=r[n.id],i=r[o.id];return a!==void 0&&i!==void 0?a-i:a!==void 0?-1:i!==void 0?1:0})),t},calculateBalance(e){let t=0;for(let r of e)t+=r.value??0;return t},formatTokenBalance(e){let t=e.toFixed(2),[r,n]=t.split(".");return{dollars:r,pennies:n}},isAddress(e,t="eip155"){switch(t){case"eip155":if(/^(?:0x)?[0-9a-f]{40}$/iu.test(e)){if(/^(?:0x)?[0-9a-f]{40}$/iu.test(e)||/^(?:0x)?[0-9A-F]{40}$/iu.test(e))return!0}else return!1;return!1;case"solana":return/[1-9A-HJ-NP-Za-km-z]{32,44}$/iu.test(e);default:return!1}},uniqueBy(e,t){let r=new Set;return e.filter(n=>{let o=n[t];return r.has(o)?!1:(r.add(o),!0)})},generateSdkVersion(e,t,r){let o=e.length===0?q.ADAPTER_TYPES.UNIVERSAL:e.map(a=>a.adapterType).join(",");return`${t}-${o}-${r}`},createAccount(e,t,r,n,o){return{namespace:e,address:t,type:r,publicKey:n,path:o}},isCaipAddress(e){if(typeof e!="string")return!1;let t=e.split(":"),r=t[0];return t.filter(Boolean).length===3&&r in B.CHAIN_NAME_MAP},isMac(){let e=window?.navigator.userAgent.toLowerCase();return e.includes("macintosh")&&!e.includes("safari")},formatTelegramSocialLoginUrl(e){let t=`--${encodeURIComponent(window?.location.href)}`,r="state=";if(new URL(e).host==="auth.magic.link"){let o="provider_authorization_url=",a=e.substring(e.indexOf(o)+o.length),i=this.injectIntoUrl(decodeURIComponent(a),r,t);return e.replace(a,encodeURIComponent(i))}return this.injectIntoUrl(e,r,t)},injectIntoUrl(e,t,r){let n=e.indexOf(t);if(n===-1)throw new Error(`${t} parameter not found in the URL: ${e}`);let o=e.indexOf("&",n),a=t.length,i=o!==-1?o:e.length,u=e.substring(0,n+a),v=e.substring(n+a,i),l=e.substring(o),S=v+r;return u+S+l}};var Lt=Symbol();var gt=Object.getPrototypeOf,tt=new WeakMap,Bt=e=>e&&(tt.has(e)?tt.get(e):gt(e)===Object.prototype||gt(e)===Array.prototype);var Ct=e=>Bt(e)&&e[Lt]||null,rt=(e,t=!0)=>{tt.set(e,t)};var nt=e=>typeof e=="object"&&e!==null,ge=new WeakMap,Le=new WeakSet,Ht=(e=Object.is,t=(l,S)=>new Proxy(l,S),r=l=>nt(l)&&!Le.has(l)&&(Array.isArray(l)||!(Symbol.iterator in l))&&!(l instanceof WeakMap)&&!(l instanceof WeakSet)&&!(l instanceof Error)&&!(l instanceof Number)&&!(l instanceof Date)&&!(l instanceof String)&&!(l instanceof RegExp)&&!(l instanceof ArrayBuffer),n=l=>{switch(l.status){case"fulfilled":return l.value;case"rejected":throw l.reason;default:throw l}},o=new WeakMap,a=(l,S,$=n)=>{let Z=o.get(l);if(Z?.[0]===S)return Z[1];let se=Array.isArray(l)?[]:Object.create(Object.getPrototypeOf(l));return rt(se,!0),o.set(l,[S,se]),Reflect.ownKeys(l).forEach(Ae=>{if(Object.getOwnPropertyDescriptor(se,Ae))return;let pe=Reflect.get(l,Ae),{enumerable:We}=Reflect.getOwnPropertyDescriptor(l,Ae),V={value:pe,enumerable:We,configurable:!0};if(Le.has(pe))rt(pe,!1);else if(pe instanceof Promise)delete V.value,V.get=()=>$(pe);else if(ge.has(pe)){let[ze,$e]=ge.get(pe);V.value=a(ze,$e(),$)}Object.defineProperty(se,Ae,V)}),Object.preventExtensions(se)},i=new WeakMap,u=[1,1],v=l=>{if(!nt(l))throw new Error("object required");let S=i.get(l);if(S)return S;let $=u[0],Z=new Set,se=(x,T=++u[0])=>{$!==T&&($=T,Z.forEach(I=>I(x,T)))},Ae=u[1],pe=(x=++u[1])=>(Ae!==x&&!Z.size&&(Ae=x,V.forEach(([T])=>{let I=T[1](x);I>$&&($=I)})),$),We=x=>(T,I)=>{let z=[...T];z[1]=[x,...z[1]],se(z,I)},V=new Map,ze=(x,T)=>{if((import.meta.env?import.meta.env.MODE:void 0)!=="production"&&V.has(x))throw new Error("prop listener already exists");if(Z.size){let I=T[3](We(x));V.set(x,[T,I])}else V.set(x,[T])},$e=x=>{var T;let I=V.get(x);I&&(V.delete(x),(T=I[1])==null||T.call(I))},Ot=x=>(Z.add(x),Z.size===1&&V.forEach(([I,z],Ie)=>{if((import.meta.env?import.meta.env.MODE:void 0)!=="production"&&z)throw new Error("remove already exists");let De=I[3](We(Ie));V.set(Ie,[I,De])}),()=>{Z.delete(x),Z.size===0&&V.forEach(([I,z],Ie)=>{z&&(z(),V.set(Ie,[I]))})}),Ye=Array.isArray(l)?[]:Object.create(Object.getPrototypeOf(l)),je=t(Ye,{deleteProperty(x,T){let I=Reflect.get(x,T);$e(T);let z=Reflect.deleteProperty(x,T);return z&&se(["delete",[T],I]),z},set(x,T,I,z){let Ie=Reflect.has(x,T),De=Reflect.get(x,T,z);if(Ie&&(e(De,I)||i.has(I)&&e(De,i.get(I))))return!0;$e(T),nt(I)&&(I=Ct(I)||I);let qe=I;if(I instanceof Promise)I.then(we=>{I.status="fulfilled",I.value=we,se(["resolve",[T],we])}).catch(we=>{I.status="rejected",I.reason=we,se(["reject",[T],we])});else{!ge.has(I)&&r(I)&&(qe=v(I));let we=!Le.has(qe)&&ge.get(qe);we&&ze(T,we)}return Reflect.set(x,T,qe,z),se(["set",[T],I,De]),!0}});i.set(l,je);let kt=[Ye,pe,a,Ot];return ge.set(je,kt),Reflect.ownKeys(l).forEach(x=>{let T=Object.getOwnPropertyDescriptor(l,x);"value"in T&&(je[x]=l[x],delete T.value,delete T.writable),Object.defineProperty(Ye,x,T)}),je})=>[v,ge,Le,e,t,r,n,o,a,i,u],[Ft]=Ht();function C(e={}){return Ft(e)}function D(e,t,r){let n=ge.get(e);(import.meta.env?import.meta.env.MODE:void 0)!=="production"&&!n&&console.warn("Please use proxy object");let o,a=[],i=n[3],u=!1,l=i(S=>{if(a.push(S),r){t(a.splice(0));return}o||(o=Promise.resolve().then(()=>{o=void 0,u&&t(a.splice(0))}))});return u=!0,()=>{u=!1,l()}}function ue(e,t){let r=ge.get(e);(import.meta.env?import.meta.env.MODE:void 0)!=="production"&&!r&&console.warn("Please use proxy object");let[n,o,a]=r;return a(n,o(),t)}function ae(e){return Le.add(e),e}function R(e,t,r,n){let o=e[t];return D(e,()=>{let a=e[t];Object.is(o,a)||r(o=a)},n)}function bt(e){let t=C({data:Array.from(e||[]),has(r){return this.data.some(n=>n[0]===r)},set(r,n){let o=this.data.find(a=>a[0]===r);return o?o[1]=n:this.data.push([r,n]),this},get(r){var n;return(n=this.data.find(o=>o[0]===r))==null?void 0:n[1]},delete(r){let n=this.data.findIndex(o=>o[0]===r);return n===-1?!1:(this.data.splice(n,1),!0)},clear(){this.data.splice(0)},get size(){return this.data.length},toJSON(){return new Map(this.data)},forEach(r){this.data.forEach(n=>{r(n[1],n[0],this)})},keys(){return this.data.map(r=>r[0]).values()},values(){return this.data.map(r=>r[1]).values()},entries(){return new Map(this.data).entries()},get[Symbol.toStringTag](){return"Map"},[Symbol.iterator](){return this.entries()}});return Object.defineProperties(t,{data:{enumerable:!1},size:{enumerable:!1},toJSON:{enumerable:!1}}),Object.seal(t),t}var Et={getFeatureValue(e,t){let r=t?.[e];return r===void 0?q.DEFAULT_FEATURES[e]:r},filterSocialsByPlatform(e){if(!e||!e.length)return e;if(g.isTelegram()){if(g.isIos())return e.filter(t=>t!=="google");if(g.isMac())return e.filter(t=>t!=="x");if(g.isAndroid())return e.filter(t=>!["facebook","x"].includes(t))}return e}};var d=C({features:q.DEFAULT_FEATURES,projectId:"",sdkType:"appkit",sdkVersion:"html-wagmi-undefined",defaultAccountTypes:q.DEFAULT_ACCOUNT_TYPES,enableNetworkSwitch:!0,experimental_preferUniversalLinks:!1,remoteFeatures:{}}),E={state:d,subscribeKey(e,t){return R(d,e,t)},setOptions(e){Object.assign(d,e)},setRemoteFeatures(e){if(!e)return;let t={...d.remoteFeatures,...e};d.remoteFeatures=t,d.remoteFeatures?.socials&&(d.remoteFeatures.socials=Et.filterSocialsByPlatform(d.remoteFeatures.socials))},setFeatures(e){if(!e)return;d.features||(d.features=q.DEFAULT_FEATURES);let t={...d.features,...e};d.features=t},setProjectId(e){d.projectId=e},setCustomRpcUrls(e){d.customRpcUrls=e},setAllWallets(e){d.allWallets=e},setIncludeWalletIds(e){d.includeWalletIds=e},setExcludeWalletIds(e){d.excludeWalletIds=e},setFeaturedWalletIds(e){d.featuredWalletIds=e},setTokens(e){d.tokens=e},setTermsConditionsUrl(e){d.termsConditionsUrl=e},setPrivacyPolicyUrl(e){d.privacyPolicyUrl=e},setCustomWallets(e){d.customWallets=e},setIsSiweEnabled(e){d.isSiweEnabled=e},setIsUniversalProvider(e){d.isUniversalProvider=e},setSdkVersion(e){d.sdkVersion=e},setMetadata(e){d.metadata=e},setDisableAppend(e){d.disableAppend=e},setEIP6963Enabled(e){d.enableEIP6963=e},setDebug(e){d.debug=e},setEnableWalletConnect(e){d.enableWalletConnect=e},setEnableWalletGuide(e){d.enableWalletGuide=e},setEnableAuthLogger(e){d.enableAuthLogger=e},setEnableWallets(e){d.enableWallets=e},setPreferUniversalLinks(e){d.experimental_preferUniversalLinks=e},setHasMultipleAddresses(e){d.hasMultipleAddresses=e},setSIWX(e){d.siwx=e},setConnectMethodsOrder(e){d.features={...d.features,connectMethodsOrder:e}},setWalletFeaturesOrder(e){d.features={...d.features,walletFeaturesOrder:e}},setSocialsOrder(e){d.remoteFeatures={...d.remoteFeatures,socials:e}},setCollapseWallets(e){d.features={...d.features,collapseWallets:e}},setEnableEmbedded(e){d.enableEmbedded=e},setAllowUnsupportedChain(e){d.allowUnsupportedChain=e},setManualWCControl(e){d.manualWCControl=e},setEnableNetworkSwitch(e){d.enableNetworkSwitch=e},setDefaultAccountTypes(e={}){Object.entries(e).forEach(([t,r])=>{r&&(d.defaultAccountTypes[t]=r)})},setUniversalProviderConfigOverride(e){d.universalProviderConfigOverride=e},getUniversalProviderConfigOverride(){return d.universalProviderConfigOverride},getSnapshot(){return ue(d)}};async function Be(...e){let t=await fetch(...e);if(!t.ok)throw new Error(`HTTP status code: ${t.status}`,{cause:t});return t}var ie=class{constructor({baseUrl:t,clientId:r}){this.baseUrl=t,this.clientId=r}async get({headers:t,signal:r,cache:n,...o}){let a=this.createUrl(o);return(await Be(a,{method:"GET",headers:t,signal:r,cache:n})).json()}async getBlob({headers:t,signal:r,...n}){let o=this.createUrl(n);return(await Be(o,{method:"GET",headers:t,signal:r})).blob()}async post({body:t,headers:r,signal:n,...o}){let a=this.createUrl(o);return(await Be(a,{method:"POST",headers:r,body:t?JSON.stringify(t):void 0,signal:n})).json()}async put({body:t,headers:r,signal:n,...o}){let a=this.createUrl(o);return(await Be(a,{method:"PUT",headers:r,body:t?JSON.stringify(t):void 0,signal:n})).json()}async delete({body:t,headers:r,signal:n,...o}){let a=this.createUrl(o);return(await Be(a,{method:"DELETE",headers:r,body:t?JSON.stringify(t):void 0,signal:n})).json()}createUrl({path:t,params:r}){let n=new URL(t,this.baseUrl);return r&&Object.entries(r).forEach(([o,a])=>{a&&n.searchParams.append(o,a)}),this.clientId&&n.searchParams.append("clientId",this.clientId),n}};var Wt=Object.freeze({enabled:!0,events:[]}),$t=new ie({baseUrl:g.getAnalyticsUrl(),clientId:null}),jt=5,qt=60*1e3,Ce=C({...Wt}),vt={state:Ce,subscribeKey(e,t){return R(Ce,e,t)},async sendError(e,t){if(!Ce.enabled)return;let r=Date.now();if(Ce.events.filter(a=>{let i=new Date(a.properties.timestamp||"").getTime();return r-i<qt}).length>=jt)return;let o={type:"error",event:t,properties:{errorType:e.name,errorMessage:e.message,stackTrace:e.stack,timestamp:new Date().toISOString()}};Ce.events.push(o);try{if(typeof window>"u")return;let{projectId:a,sdkType:i,sdkVersion:u}=E.state;await $t.post({path:"/e",params:{projectId:a,st:i,sv:u||"html-wagmi-4.2.2"},body:{eventId:g.getUUID(),url:window.location.href,domain:window.location.hostname,timestamp:new Date().toISOString(),props:{type:"error",event:t,errorType:e.name,errorMessage:e.message,stackTrace:e.stack}}})}catch{}},enable(){Ce.enabled=!0},disable(){Ce.enabled=!1},clearEvents(){Ce.events=[]}};var Pe=class e extends Error{constructor(t,r,n){super(t),this.name="AppKitError",this.category=r,this.originalError=n,Object.setPrototypeOf(this,e.prototype);let o=!1;if(n instanceof Error&&typeof n.stack=="string"&&n.stack){let a=n.stack,i=a.indexOf(`
`);if(i>-1){let u=a.substring(i+1);this.stack=`${this.name}: ${this.message}
${u}`,o=!0}}o||(Error.captureStackTrace?Error.captureStackTrace(this,e):this.stack||(this.stack=`${this.name}: ${this.message}`))}};function At(e,t){let r=e instanceof Pe?e:new Pe(e instanceof Error?e.message:String(e),t,e);throw vt.sendError(r,r.category),r}function M(e,t="INTERNAL_SDK_ERROR"){let r={};return Object.keys(e).forEach(n=>{let o=e[n];if(typeof o=="function"){let a=o;o.constructor.name==="AsyncFunction"?a=async(...i)=>{try{return await o(...i)}catch(u){return At(u,t)}}:a=(...i)=>{try{return o(...i)}catch(u){return At(u,t)}},r[n]=a}else r[n]=o}),r}var ee=C({walletImages:{},networkImages:{},chainImages:{},connectorImages:{},tokenImages:{},currencyImages:{}}),Kt={state:ee,subscribeNetworkImages(e){return D(ee.networkImages,()=>e(ee.networkImages))},subscribeKey(e,t){return R(ee,e,t)},subscribe(e){return D(ee,()=>e(ee))},setWalletImage(e,t){ee.walletImages[e]=t},setNetworkImage(e,t){ee.networkImages[e]=t},setChainImage(e,t){ee.chainImages[e]=t},setConnectorImage(e,t){ee.connectorImages={...ee.connectorImages,[e]:t}},setTokenImage(e,t){ee.tokenImages[e]=t},setCurrencyImage(e,t){ee.currencyImages[e]=t}},Y=M(Kt);var Vt={eip155:"ba0ba0cd-17c6-4806-ad93-f9d174f17900",solana:"a1b58899-f671-4276-6a5e-56ca5bd59700",polkadot:"",bip122:"0b4838db-0161-4ffe-022d-532bf03dba00",cosmos:""},ot=C({networkImagePromises:{}}),st={async fetchWalletImage(e){if(e)return await h._fetchWalletImage(e),this.getWalletImageById(e)},async fetchNetworkImage(e){if(!e)return;let t=this.getNetworkImageById(e);return t||(ot.networkImagePromises[e]||(ot.networkImagePromises[e]=h._fetchNetworkImage(e)),await ot.networkImagePromises[e],this.getNetworkImageById(e))},getWalletImageById(e){if(e)return Y.state.walletImages[e]},getWalletImage(e){if(e?.image_url)return e?.image_url;if(e?.image_id)return Y.state.walletImages[e.image_id]},getNetworkImage(e){if(e?.assets?.imageUrl)return e?.assets?.imageUrl;if(e?.assets?.imageId)return Y.state.networkImages[e.assets.imageId]},getNetworkImageById(e){if(e)return Y.state.networkImages[e]},getConnectorImage(e){if(e?.imageUrl)return e.imageUrl;if(e?.imageId)return Y.state.connectorImages[e.imageId]},getChainImage(e){return Y.state.networkImages[Vt[e]]}};var ce={PHANTOM:{id:"a797aa35c0fadbfc1a53e7f675162ed5226968b44a19ee3d24385c64d1d3c393",url:"https://phantom.app"},SOLFLARE:{id:"1ca0bdd4747578705b1939af023d120677c64fe6ca76add81fda36e350605e79",url:"https://solflare.com"},COINBASE:{id:"fd20dc426fb37566d803205b19bbc1d4096b248ac04548e3cfb6b3a38bd033aa",url:"https://go.cb-w.com"}},St={handleMobileDeeplinkRedirect(e,t){let r=window.location.href,n=encodeURIComponent(r);if(e===ce.PHANTOM.id&&!("phantom"in window)){let o=r.startsWith("https")?"https":"http",a=r.split("/")[2],i=encodeURIComponent(`${o}://${a}`);window.location.href=`${ce.PHANTOM.url}/ul/browse/${n}?ref=${i}`}e===ce.SOLFLARE.id&&!("solflare"in window)&&(window.location.href=`${ce.SOLFLARE.url}/ul/v1/browse/${n}?ref=${n}`),t===B.CHAIN.SOLANA&&e===ce.COINBASE.id&&!("coinbaseSolana"in window)&&(window.location.href=`${ce.COINBASE.url}/dapp?cb_url=${n}`)}};var Ne=Object.freeze({message:"",variant:"success",svg:void 0,open:!1,autoClose:!0}),K=C({...Ne}),Gt={state:K,subscribeKey(e,t){return R(K,e,t)},showLoading(e,t={}){this._showMessage({message:e,variant:"loading",...t})},showSuccess(e){this._showMessage({message:e,variant:"success"})},showSvg(e,t){this._showMessage({message:e,svg:t})},showError(e){let t=g.parseError(e);this._showMessage({message:t,variant:"error"})},hide(){K.message=Ne.message,K.variant=Ne.variant,K.svg=Ne.svg,K.open=Ne.open,K.autoClose=Ne.autoClose},_showMessage({message:e,svg:t,variant:r="success",autoClose:n=Ne.autoClose}){K.open?(K.open=!1,setTimeout(()=>{K.message=e,K.variant=r,K.svg=t,K.open=!0,K.autoClose=n},150)):(K.message=e,K.variant=r,K.svg=t,K.open=!0,K.autoClose=n)}},G=Gt;var zt={purchaseCurrencies:[{id:"2b92315d-eab7-5bef-84fa-089a131333f5",name:"USD Coin",symbol:"USDC",networks:[{name:"ethereum-mainnet",display_name:"Ethereum",chain_id:"1",contract_address:"0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"},{name:"polygon-mainnet",display_name:"Polygon",chain_id:"137",contract_address:"0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"}]},{id:"2b92315d-eab7-5bef-84fa-089a131333f5",name:"Ether",symbol:"ETH",networks:[{name:"ethereum-mainnet",display_name:"Ethereum",chain_id:"1",contract_address:"0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"},{name:"polygon-mainnet",display_name:"Polygon",chain_id:"137",contract_address:"0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"}]}],paymentCurrencies:[{id:"USD",payment_method_limits:[{id:"card",min:"10.00",max:"7500.00"},{id:"ach_bank_account",min:"10.00",max:"25000.00"}]},{id:"EUR",payment_method_limits:[{id:"card",min:"10.00",max:"7500.00"},{id:"ach_bank_account",min:"10.00",max:"25000.00"}]}]},yt=g.getBlockchainApiUrl(),X=C({clientId:null,api:new ie({baseUrl:yt,clientId:null}),supportedChains:{http:[],ws:[]}}),p={state:X,async get(e){let{st:t,sv:r}=p.getSdkProperties(),n=E.state.projectId,o={...e.params||{},st:t,sv:r,projectId:n};return X.api.get({...e,params:o})},getSdkProperties(){let{sdkType:e,sdkVersion:t}=E.state;return{st:e||"unknown",sv:t||"unknown"}},async isNetworkSupported(e){if(!e)return!1;try{X.supportedChains.http.length||await p.getSupportedNetworks()}catch{return!1}return X.supportedChains.http.includes(e)},async getSupportedNetworks(){try{let e=await p.get({path:"v1/supported-chains"});return X.supportedChains=e,e}catch{return X.supportedChains}},async fetchIdentity({address:e,caipNetworkId:t}){if(!await p.isNetworkSupported(t))return{avatar:"",name:""};let n=m.getIdentityFromCacheForAddress(e);if(n)return n;let o=await p.get({path:`/v1/identity/${e}`,params:{sender:s.state.activeCaipAddress?g.getPlainAddress(s.state.activeCaipAddress):void 0}});return m.updateIdentityCache({address:e,identity:o,timestamp:Date.now()}),o},async fetchTransactions({account:e,cursor:t,onramp:r,signal:n,cache:o,chainId:a}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:`/v1/account/${e}/history`,params:{cursor:t,onramp:r,chainId:a},signal:n,cache:o}):{data:[],next:void 0}},async fetchSwapQuote({amount:e,userAddress:t,from:r,to:n,gasPrice:o}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:"/v1/convert/quotes",headers:{"Content-Type":"application/json"},params:{amount:e,userAddress:t,from:r,to:n,gasPrice:o}}):{quotes:[]}},async fetchSwapTokens({chainId:e}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:"/v1/convert/tokens",params:{chainId:e}}):{tokens:[]}},async fetchTokenPrice({addresses:e}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?X.api.post({path:"/v1/fungible/price",body:{currency:"usd",addresses:e,projectId:E.state.projectId},headers:{"Content-Type":"application/json"}}):{fungibles:[]}},async fetchSwapAllowance({tokenAddress:e,userAddress:t}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:"/v1/convert/allowance",params:{tokenAddress:e,userAddress:t},headers:{"Content-Type":"application/json"}}):{allowance:"0"}},async fetchGasPrice({chainId:e}){let{st:t,sv:r}=p.getSdkProperties();if(!await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId))throw new Error("Network not supported for Gas Price");return p.get({path:"/v1/convert/gas-price",headers:{"Content-Type":"application/json"},params:{chainId:e,st:t,sv:r}})},async generateSwapCalldata({amount:e,from:t,to:r,userAddress:n,disableEstimate:o}){if(!await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId))throw new Error("Network not supported for Swaps");return X.api.post({path:"/v1/convert/build-transaction",headers:{"Content-Type":"application/json"},body:{amount:e,eip155:{slippage:q.CONVERT_SLIPPAGE_TOLERANCE},projectId:E.state.projectId,from:t,to:r,userAddress:n,disableEstimate:o}})},async generateApproveCalldata({from:e,to:t,userAddress:r}){let{st:n,sv:o}=p.getSdkProperties();if(!await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId))throw new Error("Network not supported for Swaps");return p.get({path:"/v1/convert/build-approve",headers:{"Content-Type":"application/json"},params:{userAddress:r,from:e,to:t,st:n,sv:o}})},async getBalance(e,t,r){let{st:n,sv:o}=p.getSdkProperties();if(!await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId))return G.showError("Token Balance Unavailable"),{balances:[]};let i=`${t}:${e}`,u=m.getBalanceCacheForCaipAddress(i);if(u)return u;let v=await p.get({path:`/v1/account/${e}/balance`,params:{currency:"usd",chainId:t,forceUpdate:r,st:n,sv:o}});return m.updateBalanceCache({caipAddress:i,balance:v,timestamp:Date.now()}),v},async lookupEnsName(e){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:`/v1/profile/account/${e}`,params:{apiVersion:"2"}}):{addresses:{},attributes:[]}},async reverseLookupEnsName({address:e}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:`/v1/profile/reverse/${e}`,params:{sender:_.state.address,apiVersion:"2"}}):[]},async getEnsNameSuggestions(e){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:`/v1/profile/suggestions/${e}`,params:{zone:"reown.id"}}):{suggestions:[]}},async registerEnsName({coinType:e,address:t,message:r,signature:n}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?X.api.post({path:"/v1/profile/account",body:{coin_type:e,address:t,message:r,signature:n},headers:{"Content-Type":"application/json"}}):{success:!1}},async generateOnRampURL({destinationWallets:e,partnerUserId:t,defaultNetwork:r,purchaseAmount:n,paymentAmount:o}){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?(await X.api.post({path:"/v1/generators/onrampurl",params:{projectId:E.state.projectId},body:{destinationWallets:e,defaultNetwork:r,partnerUserId:t,defaultExperience:"buy",presetCryptoAmount:n,presetFiatAmount:o}})).url:""},async getOnrampOptions(){if(!await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId))return{paymentCurrencies:[],purchaseCurrencies:[]};try{return await p.get({path:"/v1/onramp/options"})}catch{return zt}},async getOnrampQuote({purchaseCurrency:e,paymentCurrency:t,amount:r,network:n}){try{return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?await X.api.post({path:"/v1/onramp/quote",params:{projectId:E.state.projectId},body:{purchaseCurrency:e,paymentCurrency:t,amount:r,network:n}}):null}catch{return{coinbaseFee:{amount:r,currency:t.id},networkFee:{amount:r,currency:t.id},paymentSubtotal:{amount:r,currency:t.id},paymentTotal:{amount:r,currency:t.id},purchaseAmount:{amount:r,currency:t.id},quoteId:"mocked-quote-id"}}},async getSmartSessions(e){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?p.get({path:`/v1/sessions/${e}`}):[]},async revokeSmartSession(e,t,r){return await p.isNetworkSupported(s.state.activeCaipNetwork?.caipNetworkId)?X.api.post({path:`/v1/sessions/${e}/revoke`,params:{projectId:E.state.projectId},body:{pci:t,signature:r}}):{success:!1}},setClientId(e){X.clientId=e,X.api=new ie({baseUrl:yt,clientId:e})}};var ne=C({currentTab:0,tokenBalance:[],smartAccountDeployed:!1,addressLabels:new Map,allAccounts:[]}),Yt={state:ne,replaceState(e){e&&Object.assign(ne,ae(e))},subscribe(e){return s.subscribeChainProp("accountState",t=>{if(t)return e(t)})},subscribeKey(e,t,r){let n;return s.subscribeChainProp("accountState",o=>{if(o){let a=o[e];n!==a&&(n=a,t(a))}},r)},setStatus(e,t){s.setAccountProp("status",e,t)},getCaipAddress(e){return s.getAccountProp("caipAddress",e)},setCaipAddress(e,t){let r=e?g.getPlainAddress(e):void 0;t===s.state.activeChain&&(s.state.activeCaipAddress=e),s.setAccountProp("caipAddress",e,t),s.setAccountProp("address",r,t)},setBalance(e,t,r){s.setAccountProp("balance",e,r),s.setAccountProp("balanceSymbol",t,r)},setProfileName(e,t){s.setAccountProp("profileName",e,t)},setProfileImage(e,t){s.setAccountProp("profileImage",e,t)},setUser(e,t){s.setAccountProp("user",e,t)},setAddressExplorerUrl(e,t){s.setAccountProp("addressExplorerUrl",e,t)},setSmartAccountDeployed(e,t){s.setAccountProp("smartAccountDeployed",e,t)},setCurrentTab(e){s.setAccountProp("currentTab",e,s.state.activeChain)},setTokenBalance(e,t){e&&s.setAccountProp("tokenBalance",e,t)},setShouldUpdateToAddress(e,t){s.setAccountProp("shouldUpdateToAddress",e,t)},setAllAccounts(e,t){s.setAccountProp("allAccounts",e,t)},addAddressLabel(e,t,r){let n=s.getAccountProp("addressLabels",r)||new Map;n.set(e,t),s.setAccountProp("addressLabels",n,r)},removeAddressLabel(e,t){let r=s.getAccountProp("addressLabels",t)||new Map;r.delete(e),s.setAccountProp("addressLabels",r,t)},setConnectedWalletInfo(e,t){s.setAccountProp("connectedWalletInfo",e,t,!1)},setPreferredAccountType(e,t){s.setAccountProp("preferredAccountTypes",{...ne.preferredAccountTypes,[t]:e},t)},setPreferredAccountTypes(e){ne.preferredAccountTypes=e},setSocialProvider(e,t){e&&s.setAccountProp("socialProvider",e,t)},setSocialWindow(e,t){s.setAccountProp("socialWindow",e?ae(e):void 0,t)},setFarcasterUrl(e,t){s.setAccountProp("farcasterUrl",e,t)},async fetchTokenBalance(e){ne.balanceLoading=!0;let t=s.state.activeCaipNetwork?.caipNetworkId,r=s.state.activeCaipNetwork?.chainNamespace,n=s.state.activeCaipAddress,o=n?g.getPlainAddress(n):void 0;if(ne.lastRetry&&!g.isAllowedRetry(ne.lastRetry,30*q.ONE_SEC_MS))return ne.balanceLoading=!1,[];try{if(o&&t&&r){let i=(await p.getBalance(o,t)).balances.filter(u=>u.quantity.decimals!=="0");return _.setTokenBalance(i,r),ne.lastRetry=void 0,ne.balanceLoading=!1,i}}catch(a){ne.lastRetry=Date.now(),e?.(a),G.showError("Token Balance Unavailable")}finally{ne.balanceLoading=!1}return[]},resetAccount(e){s.resetAccount(e)}},_=M(Yt);var Nt={onSwitchNetwork({network:e,ignoreSwitchConfirmation:t=!1}){let r=s.state.activeCaipNetwork,n=f.state.data;if(e.id===r?.id)return;let a=_.getCaipAddress(s.state.activeChain),i=e.chainNamespace!==s.state.activeChain,u=_.getCaipAddress(e.chainNamespace),l=w.getConnectorId(s.state.activeChain)===B.CONNECTOR_ID.AUTH,S=B.AUTH_CONNECTOR_SUPPORTED_CHAINS.find($=>$===e.chainNamespace);t||l&&S?f.push("SwitchNetwork",{...n,network:e}):a&&i&&!u?f.push("SwitchActiveChain",{switchToChain:e.chainNamespace,navigateTo:"Connect",navigateWithReplace:!0,network:e}):f.push("SwitchNetwork",{...n,network:e})}};var be=C({message:"",variant:"info",open:!1}),Xt={state:be,subscribeKey(e,t){return R(be,e,t)},open(e,t){let{debug:r}=E.state,{shortMessage:n,longMessage:o}=e;r&&(be.message=n,be.variant=t,be.open=!0),o&&console.error(typeof o=="function"?o():o)},close(){be.open=!1,be.message="",be.variant="info"}},at=M(Xt);var Jt=g.getAnalyticsUrl(),Qt=new ie({baseUrl:Jt,clientId:null}),Zt=["MODAL_CREATED"],de=C({timestamp:Date.now(),reportedErrors:{},data:{type:"track",event:"MODAL_CREATED"}}),H={state:de,subscribe(e){return D(de,()=>e(de))},getSdkProperties(){let{projectId:e,sdkType:t,sdkVersion:r}=E.state;return{projectId:e,st:t,sv:r||"html-wagmi-4.2.2"}},async _sendAnalyticsEvent(e){try{let t=_.state.address;if(Zt.includes(e.data.event)||typeof window>"u")return;await Qt.post({path:"/e",params:H.getSdkProperties(),body:{eventId:g.getUUID(),url:window.location.href,domain:window.location.hostname,timestamp:e.timestamp,props:{...e.data,address:t}}}),de.reportedErrors.FORBIDDEN=!1}catch(t){t instanceof Error&&t.cause instanceof Response&&t.cause.status===B.HTTP_STATUS_CODES.FORBIDDEN&&!de.reportedErrors.FORBIDDEN&&(at.open({shortMessage:"Invalid App Configuration",longMessage:`Origin ${ye()?window.origin:"uknown"} not found on Allowlist - update configuration on cloud.reown.com`},"error"),de.reportedErrors.FORBIDDEN=!0)}},sendEvent(e){de.timestamp=Date.now(),de.data=e,E.state.features?.analytics&&H._sendAnalyticsEvent(de)}};var Re=C({loading:!1,open:!1,selectedNetworkId:void 0,activeChain:void 0,initialized:!1}),me={state:Re,subscribe(e){return D(Re,()=>e(Re))},subscribeOpen(e){return R(Re,"open",e)},set(e){Object.assign(Re,{...Re,...e})}};var J=C({loading:!1,loadingNamespaceMap:new Map,open:!1,shake:!1,namespace:void 0}),er={state:J,subscribe(e){return D(J,()=>e(J))},subscribeKey(e,t){return R(J,e,t)},async open(e){let t=_.state.status==="connected",r=e?.namespace,n=s.state.activeChain,o=r&&r!==n,a=s.getAccountData(e?.namespace)?.caipAddress;if(A.state.wcBasic?h.prefetch({fetchNetworkImages:!1,fetchConnectorImages:!1}):await h.prefetch({fetchConnectorImages:!t,fetchFeaturedWallets:!t,fetchRecommendedWallets:!t}),w.setFilterByNamespace(e?.namespace),j.setLoading(!0,r),r&&o){let i=s.getNetworkData(r)?.caipNetwork||s.getRequestedCaipNetworks(r)[0];i&&Nt.onSwitchNetwork({network:i,ignoreSwitchConfirmation:!0})}else{let i=s.state.noAdapters;E.state.manualWCControl||i&&!a?g.isMobile()?f.reset("AllWallets"):f.reset("ConnectingWalletConnectBasic"):e?.view?f.reset(e.view,e.data):a?f.reset("Account"):f.reset("Connect")}J.open=!0,me.set({open:!0}),H.sendEvent({type:"track",event:"MODAL_OPEN",properties:{connected:!!a}})},close(){let e=E.state.enableEmbedded,t=!!s.state.activeCaipAddress;J.open&&H.sendEvent({type:"track",event:"MODAL_CLOSE",properties:{connected:t}}),J.open=!1,f.reset("Connect"),j.clearLoading(),e?t?f.replace("Account"):f.push("Connect"):me.set({open:!1}),A.resetUri()},setLoading(e,t){t&&J.loadingNamespaceMap.set(t,e),J.loading=e,me.set({loading:e})},clearLoading(){J.loadingNamespaceMap.clear(),J.loading=!1},shake(){J.shake||(J.shake=!0,setTimeout(()=>{J.shake=!1},500))}},j=M(er);var L=C({view:"Connect",history:["Connect"],transactionStack:[]}),tr={state:L,subscribeKey(e,t){return R(L,e,t)},pushTransactionStack(e){L.transactionStack.push(e)},popTransactionStack(e){let t=L.transactionStack.pop();if(!t)return;let{onSuccess:r,onError:n,onCancel:o}=t;switch(e){case"success":r?.();break;case"error":n?.(),f.goBack();break;case"cancel":o?.(),f.goBack();break;default:}},push(e,t){e!==L.view&&(L.view=e,L.history.push(e),L.data=t)},reset(e,t){L.view=e,L.history=[e],L.data=t},replace(e,t){L.history.at(-1)===e||(L.view=e,L.history[L.history.length-1]=e,L.data=t)},goBack(){let e=s.state.activeCaipAddress,t=f.state.view==="ConnectingFarcaster",r=!e&&t;if(L.history.length>1){L.history.pop();let[n]=L.history.slice(-1);n&&(e&&n==="Connect"?L.view="Account":L.view=n)}else j.close();L.data?.wallet&&(L.data.wallet=void 0),setTimeout(()=>{if(r){_.setFarcasterUrl(void 0,s.state.activeChain);let n=w.getAuthConnector();n?.provider?.reload();let o=ue(E.state);n?.provider?.syncDappData?.({metadata:o.metadata,sdkVersion:o.sdkVersion,projectId:o.projectId,sdkType:o.sdkType})}},100)},goBackToIndex(e){if(L.history.length>1){L.history=L.history.slice(0,e+1);let[t]=L.history.slice(-1);t&&(L.view=t)}},goBackOrCloseModal(){f.state.history.length>1?f.goBack():j.close()}},f=M(tr);var he=C({themeMode:"dark",themeVariables:{},w3mThemeVariables:void 0}),it={state:he,subscribe(e){return D(he,()=>e(he))},setThemeMode(e){he.themeMode=e;try{let t=w.getAuthConnector();if(t){let r=it.getSnapshot().themeVariables;t.provider.syncTheme({themeMode:e,themeVariables:r,w3mThemeVariables:re(r,e)})}}catch{console.info("Unable to sync theme to auth connector")}},setThemeVariables(e){he.themeVariables={...he.themeVariables,...e};try{let t=w.getAuthConnector();if(t){let r=it.getSnapshot().themeVariables;t.provider.syncTheme({themeVariables:r,w3mThemeVariables:re(he.themeVariables,he.themeMode)})}}catch{console.info("Unable to sync theme to auth connector")}},getSnapshot(){return ue(he)}},Oe=M(it);var _t={eip155:void 0,solana:void 0,polkadot:void 0,bip122:void 0,cosmos:void 0},O=C({allConnectors:[],connectors:[],activeConnector:void 0,filterByNamespace:void 0,activeConnectorIds:{..._t},filterByNamespaceMap:{eip155:!0,solana:!0,polkadot:!0,bip122:!0,cosmos:!0}}),rr={state:O,subscribe(e){return D(O,()=>{e(O)})},subscribeKey(e,t){return R(O,e,t)},initialize(e){e.forEach(t=>{let r=m.getConnectedConnectorId(t);r&&w.setConnectorId(r,t)})},setActiveConnector(e){e&&(O.activeConnector=ae(e))},setConnectors(e){e.filter(o=>!O.allConnectors.some(a=>a.id===o.id&&w.getConnectorName(a.name)===w.getConnectorName(o.name)&&a.chain===o.chain)).forEach(o=>{o.type!=="MULTI_CHAIN"&&O.allConnectors.push(ae(o))});let r=w.getEnabledNamespaces(),n=w.getEnabledConnectors(r);O.connectors=w.mergeMultiChainConnectors(n)},filterByNamespaces(e){Object.keys(O.filterByNamespaceMap).forEach(t=>{O.filterByNamespaceMap[t]=!1}),e.forEach(t=>{O.filterByNamespaceMap[t]=!0}),w.updateConnectorsForEnabledNamespaces()},filterByNamespace(e,t){O.filterByNamespaceMap[e]=t,w.updateConnectorsForEnabledNamespaces()},updateConnectorsForEnabledNamespaces(){let e=w.getEnabledNamespaces(),t=w.getEnabledConnectors(e),r=w.areAllNamespacesEnabled();O.connectors=w.mergeMultiChainConnectors(t),r?h.clearFilterByNamespaces():h.filterByNamespaces(e)},getEnabledNamespaces(){return Object.entries(O.filterByNamespaceMap).filter(([e,t])=>t).map(([e])=>e)},getEnabledConnectors(e){return O.allConnectors.filter(t=>e.includes(t.chain))},areAllNamespacesEnabled(){return Object.values(O.filterByNamespaceMap).every(e=>e)},mergeMultiChainConnectors(e){let t=w.generateConnectorMapByName(e),r=[];return t.forEach(n=>{let o=n[0],a=o?.id===B.CONNECTOR_ID.AUTH;n.length>1&&o?r.push({name:o.name,imageUrl:o.imageUrl,imageId:o.imageId,connectors:[...n],type:a?"AUTH":"MULTI_CHAIN",chain:"eip155",id:o?.id||""}):o&&r.push(o)}),r},generateConnectorMapByName(e){let t=new Map;return e.forEach(r=>{let{name:n}=r,o=w.getConnectorName(n);if(!o)return;let a=t.get(o)||[];a.find(u=>u.chain===r.chain)||a.push(r),t.set(o,a)}),t},getConnectorName(e){return e&&({"Trust Wallet":"Trust"}[e]||e)},getUniqueConnectorsByName(e){let t=[];return e.forEach(r=>{t.find(n=>n.chain===r.chain)||t.push(r)}),t},addConnector(e){if(e.id===B.CONNECTOR_ID.AUTH){let t=e,r=ue(E.state),n=Oe.getSnapshot().themeMode,o=Oe.getSnapshot().themeVariables;t?.provider?.syncDappData?.({metadata:r.metadata,sdkVersion:r.sdkVersion,projectId:r.projectId,sdkType:r.sdkType}),t?.provider?.syncTheme({themeMode:n,themeVariables:o,w3mThemeVariables:re(o,n)}),w.setConnectors([e])}else w.setConnectors([e])},getAuthConnector(e){let t=e||s.state.activeChain,r=O.connectors.find(n=>n.id===B.CONNECTOR_ID.AUTH);if(r)return r?.connectors?.length?r.connectors.find(o=>o.chain===t):r},getAnnouncedConnectorRdns(){return O.connectors.filter(e=>e.type==="ANNOUNCED").map(e=>e.info?.rdns)},getConnectorById(e){return O.allConnectors.find(t=>t.id===e)},getConnector(e,t){return O.allConnectors.filter(n=>n.chain===s.state.activeChain).find(n=>n.explorerId===e||n.info?.rdns===t)},syncIfAuthConnector(e){if(e.id!=="ID_AUTH")return;let t=e,r=ue(E.state),n=Oe.getSnapshot().themeMode,o=Oe.getSnapshot().themeVariables;t?.provider?.syncDappData?.({metadata:r.metadata,sdkVersion:r.sdkVersion,sdkType:r.sdkType,projectId:r.projectId}),t.provider.syncTheme({themeMode:n,themeVariables:o,w3mThemeVariables:re(o,n)})},getConnectorsByNamespace(e){let t=O.allConnectors.filter(r=>r.chain===e);return w.mergeMultiChainConnectors(t)},selectWalletConnector(e){let t=w.getConnector(e.id,e.rdns),r=s.state.activeChain;St.handleMobileDeeplinkRedirect(t?.explorerId||e.id,r),t?f.push("ConnectingExternal",{connector:t}):f.push("ConnectingWalletConnect",{wallet:e})},getConnectors(e){return e?w.getConnectorsByNamespace(e):w.mergeMultiChainConnectors(O.allConnectors)},setFilterByNamespace(e){O.filterByNamespace=e,O.connectors=w.getConnectors(e),h.setFilterByNamespace(e)},setConnectorId(e,t){e&&(O.activeConnectorIds={...O.activeConnectorIds,[t]:e},m.setConnectedConnectorId(t,e))},removeConnectorId(e){O.activeConnectorIds={...O.activeConnectorIds,[e]:void 0},m.deleteConnectedConnectorId(e)},getConnectorId(e){if(e)return O.activeConnectorIds[e]},isConnected(e){return e?!!O.activeConnectorIds[e]:Object.values(O.activeConnectorIds).some(t=>!!t)},resetConnectorIds(){O.activeConnectorIds={..._t}}},w=M(rr);var nr="https://secure.walletconnect.org/sdk",gs=(typeof process<"u"&&typeof process.env<"u"?process.env.NEXT_PUBLIC_SECURE_SITE_SDK_URL:void 0)||nr,Cs=(typeof process<"u"&&typeof process.env<"u"?process.env.NEXT_PUBLIC_DEFAULT_LOG_LEVEL:void 0)||"error",bs=(typeof process<"u"&&typeof process.env<"u"?process.env.NEXT_PUBLIC_SECURE_SITE_SDK_VERSION:void 0)||"4";var fe={SAFE_RPC_METHODS:["eth_accounts","eth_blockNumber","eth_call","eth_chainId","eth_estimateGas","eth_feeHistory","eth_gasPrice","eth_getAccount","eth_getBalance","eth_getBlockByHash","eth_getBlockByNumber","eth_getBlockReceipts","eth_getBlockTransactionCountByHash","eth_getBlockTransactionCountByNumber","eth_getCode","eth_getFilterChanges","eth_getFilterLogs","eth_getLogs","eth_getProof","eth_getStorageAt","eth_getTransactionByBlockHashAndIndex","eth_getTransactionByBlockNumberAndIndex","eth_getTransactionByHash","eth_getTransactionCount","eth_getTransactionReceipt","eth_getUncleCountByBlockHash","eth_getUncleCountByBlockNumber","eth_maxPriorityFeePerGas","eth_newBlockFilter","eth_newFilter","eth_newPendingTransactionFilter","eth_sendRawTransaction","eth_syncing","eth_uninstallFilter","wallet_getCapabilities","wallet_getCallsStatus","eth_getUserOperationReceipt","eth_estimateUserOperationGas","eth_getUserOperationByHash","eth_supportedEntryPoints","wallet_getAssets"],NOT_SAFE_RPC_METHODS:["personal_sign","eth_signTypedData_v4","eth_sendTransaction","solana_signMessage","solana_signTransaction","solana_signAllTransactions","solana_signAndSendTransaction","wallet_sendCalls","wallet_grantPermissions","wallet_revokePermissions","eth_sendUserOperation"],GET_CHAIN_ID:"eth_chainId",RPC_METHOD_NOT_ALLOWED_MESSAGE:"Requested RPC call is not allowed",RPC_METHOD_NOT_ALLOWED_UI_MESSAGE:"Action not allowed",ACCOUNT_TYPES:{EOA:"eoa",SMART_ACCOUNT:"smartAccount"}};var F=C({transactions:[],coinbaseTransactions:{},transactionsByYear:{},lastNetworkInView:void 0,loading:!1,empty:!1,next:void 0}),or={state:F,subscribe(e){return D(F,()=>e(F))},setLastNetworkInView(e){F.lastNetworkInView=e},async fetchTransactions(e,t){if(!e)throw new Error("Transactions can't be fetched without an accountAddress");F.loading=!0;try{let r=await p.fetchTransactions({account:e,cursor:F.next,onramp:t,cache:t==="coinbase"?"no-cache":void 0,chainId:s.state.activeCaipNetwork?.caipNetworkId}),n=ke.filterSpamTransactions(r.data),o=ke.filterByConnectedChain(n),a=[...F.transactions,...o];F.loading=!1,t==="coinbase"?F.coinbaseTransactions=ke.groupTransactionsByYearAndMonth(F.coinbaseTransactions,r.data):(F.transactions=a,F.transactionsByYear=ke.groupTransactionsByYearAndMonth(F.transactionsByYear,o)),F.empty=a.length===0,F.next=r.next?r.next:void 0}catch{let n=s.state.activeChain;H.sendEvent({type:"track",event:"ERROR_FETCH_TRANSACTIONS",properties:{address:e,projectId:E.state.projectId,cursor:F.next,isSmartAccount:_.state.preferredAccountTypes?.[n]===fe.ACCOUNT_TYPES.SMART_ACCOUNT}}),G.showError("Failed to fetch transactions"),F.loading=!1,F.empty=!0,F.next=void 0}},groupTransactionsByYearAndMonth(e={},t=[]){let r=e;return t.forEach(n=>{let o=new Date(n.metadata.minedAt).getFullYear(),a=new Date(n.metadata.minedAt).getMonth(),i=r[o]??{},v=(i[a]??[]).filter(l=>l.id!==n.id);r[o]={...i,[a]:[...v,n].sort((l,S)=>new Date(S.metadata.minedAt).getTime()-new Date(l.metadata.minedAt).getTime())}}),r},filterSpamTransactions(e){return e.filter(t=>!t.transfers.every(n=>n.nft_info?.flags.is_spam===!0))},filterByConnectedChain(e){let t=s.state.activeCaipNetwork?.caipNetworkId;return e.filter(n=>n.metadata.chain===t)},clearCursor(){F.next=void 0},resetTransactions(){F.transactions=[],F.transactionsByYear={},F.lastNetworkInView=void 0,F.loading=!1,F.empty=!1,F.next=void 0}},ke=M(or,"API_ERROR");var W=C({connections:new Map,wcError:!1,buffering:!1,status:"disconnected"}),_e,sr={state:W,subscribeKey(e,t){return R(W,e,t)},_getClient(){return W._client},setClient(e){W._client=ae(e)},async connectWalletConnect(){if(g.isTelegram()||g.isSafari()&&g.isIos()){if(_e){await _e,_e=void 0;return}if(!g.isPairingExpired(W?.wcPairingExpiry)){let e=W.wcUri;W.wcUri=e;return}_e=A._getClient()?.connectWalletConnect?.().catch(()=>{}),A.state.status="connecting",await _e,_e=void 0,W.wcPairingExpiry=void 0,A.state.status="connected"}else await A._getClient()?.connectWalletConnect?.()},async connectExternal(e,t,r=!0){await A._getClient()?.connectExternal?.(e),r&&s.setActiveNamespace(t)},async reconnectExternal(e){await A._getClient()?.reconnectExternal?.(e);let t=e.chain||s.state.activeChain;t&&w.setConnectorId(e.id,t)},async setPreferredAccountType(e,t){j.setLoading(!0,s.state.activeChain);let r=w.getAuthConnector();r&&(_.setPreferredAccountType(e,t),await r.provider.setPreferredAccount(e),m.setPreferredAccountTypes(_.state.preferredAccountTypes??{[t]:e}),await A.reconnectExternal(r),j.setLoading(!1,s.state.activeChain),H.sendEvent({type:"track",event:"SET_PREFERRED_ACCOUNT_TYPE",properties:{accountType:e,network:s.state.activeCaipNetwork?.caipNetworkId||""}}))},async signMessage(e){return A._getClient()?.signMessage(e)},parseUnits(e,t){return A._getClient()?.parseUnits(e,t)},formatUnits(e,t){return A._getClient()?.formatUnits(e,t)},async sendTransaction(e){return A._getClient()?.sendTransaction(e)},async getCapabilities(e){return A._getClient()?.getCapabilities(e)},async grantPermissions(e){return A._getClient()?.grantPermissions(e)},async walletGetAssets(e){return A._getClient()?.walletGetAssets(e)??{}},async estimateGas(e){return A._getClient()?.estimateGas(e)},async writeContract(e){return A._getClient()?.writeContract(e)},async getEnsAddress(e){return A._getClient()?.getEnsAddress(e)},async getEnsAvatar(e){return A._getClient()?.getEnsAvatar(e)},checkInstalled(e){return A._getClient()?.checkInstalled?.(e)||!1},resetWcConnection(){W.wcUri=void 0,W.wcPairingExpiry=void 0,W.wcLinking=void 0,W.recentWallet=void 0,W.status="disconnected",ke.resetTransactions(),m.deleteWalletConnectDeepLink()},resetUri(){W.wcUri=void 0,W.wcPairingExpiry=void 0,_e=void 0},finalizeWcConnection(){let{wcLinking:e,recentWallet:t}=A.state;e&&m.setWalletConnectDeepLink(e),t&&m.setAppKitRecent(t),H.sendEvent({type:"track",event:"CONNECT_SUCCESS",properties:{method:e?"mobile":"qrcode",name:f.state.data?.wallet?.name||"Unknown"}})},setWcBasic(e){W.wcBasic=e},setUri(e){W.wcUri=e,W.wcPairingExpiry=g.getPairingExpiry()},setWcLinking(e){W.wcLinking=e},setWcError(e){W.wcError=e,W.buffering=!1},setRecentWallet(e){W.recentWallet=e},setBuffering(e){W.buffering=e},setStatus(e){W.status=e},async disconnect(e){try{await A._getClient()?.disconnect(e)}catch(t){throw new Pe("Failed to disconnect","INTERNAL_SDK_ERROR",t)}},setConnections(e,t){W.connections.set(t,e)},switchAccount({connection:e,address:t,namespace:r}){if(w.state.activeConnectorIds[r]===e.connectorId){let a=s.state.activeCaipNetwork;if(a){let i=`${r}:${a.id}:${t}`;_.setCaipAddress(i,r)}else console.warn(`No current network found for namespace "${r}"`)}else{let a=w.getConnector(e.connectorId);a?A.connectExternal(a,r):console.warn(`No connector found for namespace "${r}"`)}}},A=M(sr);var Ke={createBalance(e,t){let r={name:e.metadata.name||"",symbol:e.metadata.symbol||"",decimals:e.metadata.decimals||0,value:e.metadata.value||0,price:e.metadata.price||0,iconUrl:e.metadata.iconUrl||""};return{name:r.name,symbol:r.symbol,chainId:t,address:e.address==="native"?void 0:this.convertAddressToCAIP10Address(e.address,t),value:r.value,price:r.price,quantity:{decimals:r.decimals.toString(),numeric:this.convertHexToBalance({hex:e.balance,decimals:r.decimals})},iconUrl:r.iconUrl}},convertHexToBalance({hex:e,decimals:t}){return dt(BigInt(e),t)},convertAddressToCAIP10Address(e,t){return`${t}:${e}`},createCAIP2ChainId(e,t){return`${t}:${parseInt(e,16)}`},getChainIdHexFromCAIP2ChainId(e){let t=e.split(":");if(t.length<2||!t[1])return"0x0";let r=t[1],n=parseInt(r,10);return isNaN(n)?"0x0":`0x${n.toString(16)}`},isWalletGetAssetsResponse(e){return typeof e!="object"||e===null?!1:Object.values(e).every(t=>Array.isArray(t)&&t.every(r=>this.isValidAsset(r)))},isValidAsset(e){return typeof e=="object"&&e!==null&&typeof e.address=="string"&&typeof e.balance=="string"&&(e.type==="ERC20"||e.type==="NATIVE")&&typeof e.metadata=="object"&&e.metadata!==null&&typeof e.metadata.name=="string"&&typeof e.metadata.symbol=="string"&&typeof e.metadata.decimals=="number"&&typeof e.metadata.price=="number"&&typeof e.metadata.iconUrl=="string"}};var ct={async getMyTokensWithBalance(e){let t=_.state.address,r=s.state.activeCaipNetwork;if(!t||!r)return[];if(r.chainNamespace==="eip155"){let o=await this.getEIP155Balances(t,r);if(o)return this.filterLowQualityTokens(o)}let n=await p.getBalance(t,r.caipNetworkId,e);return this.filterLowQualityTokens(n.balances)},async getEIP155Balances(e,t){try{let r=Ke.getChainIdHexFromCAIP2ChainId(t.caipNetworkId);if(!(await A.getCapabilities(e))?.[r]?.assetDiscovery?.supported)return null;let o=await A.walletGetAssets({account:e,chainFilter:[r]});return Ke.isWalletGetAssetsResponse(o)?(o[r]||[]).map(i=>Ke.createBalance(i,t.caipNetworkId)):null}catch{return null}},filterLowQualityTokens(e){return e.filter(t=>t.quantity.decimals!=="0")},mapBalancesToSwapTokens(e){return e?.map(t=>({...t,address:t?.address?t.address:s.getActiveNetworkTokenAddress(),decimals:parseInt(t.quantity.decimals,10),logoUri:t.iconUrl,eip2612:!1}))||[]}};var U=C({tokenBalances:[],loading:!1}),ar={state:U,subscribe(e){return D(U,()=>e(U))},subscribeKey(e,t){return R(U,e,t)},setToken(e){e&&(U.token=ae(e))},setTokenAmount(e){U.sendTokenAmount=e},setReceiverAddress(e){U.receiverAddress=e},setReceiverProfileImageUrl(e){U.receiverProfileImageUrl=e},setReceiverProfileName(e){U.receiverProfileName=e},setNetworkBalanceInUsd(e){U.networkBalanceInUSD=e},setLoading(e){U.loading=e},async sendToken(){try{switch(k.setLoading(!0),s.state.activeCaipNetwork?.chainNamespace){case"eip155":await k.sendEvmToken();return;case"solana":await k.sendSolanaToken();return;default:throw new Error("Unsupported chain")}}finally{k.setLoading(!1)}},async sendEvmToken(){let e=s.state.activeChain,t=_.state.preferredAccountTypes?.[e];if(!k.state.sendTokenAmount||!k.state.receiverAddress)throw new Error("An amount and receiver address are required");if(!k.state.token)throw new Error("A token is required");k.state.token?.address?(H.sendEvent({type:"track",event:"SEND_INITIATED",properties:{isSmartAccount:t===fe.ACCOUNT_TYPES.SMART_ACCOUNT,token:k.state.token.address,amount:k.state.sendTokenAmount,network:s.state.activeCaipNetwork?.caipNetworkId||""}}),await k.sendERC20Token({receiverAddress:k.state.receiverAddress,tokenAddress:k.state.token.address,sendTokenAmount:k.state.sendTokenAmount,decimals:k.state.token.quantity.decimals})):(H.sendEvent({type:"track",event:"SEND_INITIATED",properties:{isSmartAccount:t===fe.ACCOUNT_TYPES.SMART_ACCOUNT,token:k.state.token.symbol||"",amount:k.state.sendTokenAmount,network:s.state.activeCaipNetwork?.caipNetworkId||""}}),await k.sendNativeToken({receiverAddress:k.state.receiverAddress,sendTokenAmount:k.state.sendTokenAmount,decimals:k.state.token.quantity.decimals}))},async fetchTokenBalance(e){U.loading=!0;let t=s.state.activeCaipNetwork?.caipNetworkId,r=s.state.activeCaipNetwork?.chainNamespace,n=s.state.activeCaipAddress,o=n?g.getPlainAddress(n):void 0;if(U.lastRetry&&!g.isAllowedRetry(U.lastRetry,30*q.ONE_SEC_MS))return U.loading=!1,[];try{if(o&&t&&r){let a=await ct.getMyTokensWithBalance();return U.tokenBalances=a,U.lastRetry=void 0,a}}catch(a){U.lastRetry=Date.now(),e?.(a),G.showError("Token Balance Unavailable")}finally{U.loading=!1}return[]},fetchNetworkBalance(){if(U.tokenBalances.length===0)return;let e=ct.mapBalancesToSwapTokens(U.tokenBalances);if(!e)return;let t=e.find(r=>r.address===s.getActiveNetworkTokenAddress());t&&(U.networkBalanceInUSD=t?Je.multiply(t.quantity.numeric,t.price).toString():"0")},async sendNativeToken(e){f.pushTransactionStack({});let t=e.receiverAddress,r=_.state.address,n=A.parseUnits(e.sendTokenAmount.toString(),Number(e.decimals));await A.sendTransaction({chainNamespace:"eip155",to:t,address:r,data:"0x",value:n??BigInt(0)}),H.sendEvent({type:"track",event:"SEND_SUCCESS",properties:{isSmartAccount:_.state.preferredAccountTypes?.eip155===fe.ACCOUNT_TYPES.SMART_ACCOUNT,token:k.state.token?.symbol||"",amount:e.sendTokenAmount,network:s.state.activeCaipNetwork?.caipNetworkId||""}}),A._getClient()?.updateBalance("eip155"),k.resetSend()},async sendERC20Token(e){f.pushTransactionStack({onSuccess(){f.replace("Account")}});let t=A.parseUnits(e.sendTokenAmount.toString(),Number(e.decimals));if(_.state.address&&e.sendTokenAmount&&e.receiverAddress&&e.tokenAddress){let r=g.getPlainAddress(e.tokenAddress);await A.writeContract({fromAddress:_.state.address,tokenAddress:r,args:[e.receiverAddress,t??BigInt(0)],method:"transfer",abi:Qe.getERC20Abi(r),chainNamespace:"eip155"}),k.resetSend()}},async sendSolanaToken(){if(!k.state.sendTokenAmount||!k.state.receiverAddress)throw new Error("An amount and receiver address are required");f.pushTransactionStack({onSuccess(){f.replace("Account")}}),await A.sendTransaction({chainNamespace:"solana",to:k.state.receiverAddress,value:k.state.sendTokenAmount}),A._getClient()?.updateBalance("solana"),k.resetSend()},resetSend(){U.token=void 0,U.sendTokenAmount=void 0,U.receiverAddress=void 0,U.receiverProfileImageUrl=void 0,U.receiverProfileName=void 0,U.loading=!1,U.tokenBalances=[]}},k=M(ar);var lt={currentTab:0,tokenBalance:[],smartAccountDeployed:!1,addressLabels:new Map,allAccounts:[],user:void 0},Ve={caipNetwork:void 0,supportsAllNetworks:!0,smartAccountEnabledNetworks:[]},c=C({chains:bt(),activeCaipAddress:void 0,activeChain:void 0,activeCaipNetwork:void 0,noAdapters:!1,universalAdapter:{networkControllerClient:void 0,connectionControllerClient:void 0},isSwitchingNamespace:!1}),ir={state:c,subscribe(e){return D(c,()=>{e(c)})},subscribeKey(e,t){return R(c,e,t)},subscribeChainProp(e,t,r){let n;return D(c.chains,()=>{let o=r||c.activeChain;if(o){let a=c.chains.get(o)?.[e];n!==a&&(n=a,t(a))}})},initialize(e,t,r){let{chainId:n,namespace:o}=m.getActiveNetworkProps(),a=t?.find(S=>S.id.toString()===n?.toString()),u=e.find(S=>S?.namespace===o)||e?.[0],v=e.map(S=>S.namespace).filter(S=>S!==void 0),l=E.state.enableEmbedded?new Set([...v]):new Set([...t?.map(S=>S.chainNamespace)??[]]);(e?.length===0||!u)&&(c.noAdapters=!0),c.noAdapters||(c.activeChain=u?.namespace,c.activeCaipNetwork=a,s.setChainNetworkData(u?.namespace,{caipNetwork:a}),c.activeChain&&me.set({activeChain:u?.namespace})),l.forEach(S=>{let $=t?.filter(Z=>Z.chainNamespace===S);s.state.chains.set(S,{namespace:S,networkState:C({...Ve,caipNetwork:$?.[0]}),accountState:C(lt),caipNetworks:$??[],...r}),s.setRequestedCaipNetworks($??[],S)})},removeAdapter(e){if(c.activeChain===e){let t=Array.from(c.chains.entries()).find(([r])=>r!==e);if(t){let r=t[1]?.caipNetworks?.[0];r&&s.setActiveCaipNetwork(r)}}c.chains.delete(e)},addAdapter(e,{networkControllerClient:t,connectionControllerClient:r},n){c.chains.set(e.namespace,{namespace:e.namespace,networkState:{...Ve,caipNetwork:n[0]},accountState:lt,caipNetworks:n,connectionControllerClient:r,networkControllerClient:t}),s.setRequestedCaipNetworks(n?.filter(o=>o.chainNamespace===e.namespace)??[],e.namespace)},addNetwork(e){let t=c.chains.get(e.chainNamespace);if(t){let r=[...t.caipNetworks||[]];t.caipNetworks?.find(n=>n.id===e.id)||r.push(e),c.chains.set(e.chainNamespace,{...t,caipNetworks:r}),s.setRequestedCaipNetworks(r,e.chainNamespace),w.filterByNamespace(e.chainNamespace,!0)}},removeNetwork(e,t){let r=c.chains.get(e);if(r){let n=c.activeCaipNetwork?.id===t,o=[...r.caipNetworks?.filter(a=>a.id!==t)||[]];n&&r?.caipNetworks?.[0]&&s.setActiveCaipNetwork(r.caipNetworks[0]),c.chains.set(e,{...r,caipNetworks:o}),s.setRequestedCaipNetworks(o||[],e),o.length===0&&w.filterByNamespace(e,!1)}},setAdapterNetworkState(e,t){let r=c.chains.get(e);r&&(r.networkState={...r.networkState||Ve,...t},c.chains.set(e,r))},setChainAccountData(e,t,r=!0){if(!e)throw new Error("Chain is required to update chain account data");let n=c.chains.get(e);if(n){let o={...n.accountState||lt,...t};c.chains.set(e,{...n,accountState:o}),(c.chains.size===1||c.activeChain===e)&&(t.caipAddress&&(c.activeCaipAddress=t.caipAddress),_.replaceState(o))}},setChainNetworkData(e,t){if(!e)return;let r=c.chains.get(e);if(r){let n={...r.networkState||Ve,...t};c.chains.set(e,{...r,networkState:n})}},setAccountProp(e,t,r,n=!0){s.setChainAccountData(r,{[e]:t},n),e==="status"&&t==="disconnected"&&r&&w.removeConnectorId(r)},setActiveNamespace(e){c.activeChain=e;let t=e?c.chains.get(e):void 0,r=t?.networkState?.caipNetwork;r?.id&&e&&(c.activeCaipAddress=t?.accountState?.caipAddress,c.activeCaipNetwork=r,s.setChainNetworkData(e,{caipNetwork:r}),m.setActiveCaipNetworkId(r?.caipNetworkId),me.set({activeChain:e,selectedNetworkId:r?.caipNetworkId}))},setActiveCaipNetwork(e){if(!e)return;c.activeChain!==e.chainNamespace&&s.setIsSwitchingNamespace(!0);let t=c.chains.get(e.chainNamespace);c.activeChain=e.chainNamespace,c.activeCaipNetwork=e,s.setChainNetworkData(e.chainNamespace,{caipNetwork:e}),t?.accountState?.address?c.activeCaipAddress=`${e.chainNamespace}:${e.id}:${t?.accountState?.address}`:c.activeCaipAddress=void 0,s.setAccountProp("caipAddress",c.activeCaipAddress,e.chainNamespace),t&&_.replaceState(t.accountState),k.resetSend(),me.set({activeChain:c.activeChain,selectedNetworkId:c.activeCaipNetwork?.caipNetworkId}),m.setActiveCaipNetworkId(e.caipNetworkId),!s.checkIfSupportedNetwork(e.chainNamespace)&&E.state.enableNetworkSwitch&&!E.state.allowUnsupportedChain&&!A.state.wcBasic&&s.showUnsupportedChainUI()},addCaipNetwork(e){if(!e)return;let t=c.chains.get(e.chainNamespace);t&&t?.caipNetworks?.push(e)},async switchActiveNamespace(e){if(!e)return;let t=e!==s.state.activeChain,r=s.getNetworkData(e)?.caipNetwork,n=s.getCaipNetworkByNamespace(e,r?.id);t&&n&&await s.switchActiveNetwork(n)},async switchActiveNetwork(e){let r=!s.state.chains.get(s.state.activeChain)?.caipNetworks?.some(o=>o.id===c.activeCaipNetwork?.id),n=s.getNetworkControllerClient(e.chainNamespace);if(n){try{await n.switchCaipNetwork(e),r&&j.close()}catch{f.goBack()}H.sendEvent({type:"track",event:"SWITCH_NETWORK",properties:{network:e.caipNetworkId}})}},getNetworkControllerClient(e){let t=e||c.activeChain,r=c.chains.get(t);if(!r)throw new Error("Chain adapter not found");if(!r.networkControllerClient)throw new Error("NetworkController client not set");return r.networkControllerClient},getConnectionControllerClient(e){let t=e||c.activeChain;if(!t)throw new Error("Chain is required to get connection controller client");let r=c.chains.get(t);if(!r?.connectionControllerClient)throw new Error("ConnectionController client not set");return r.connectionControllerClient},getAccountProp(e,t){let r=c.activeChain;if(t&&(r=t),!r)return;let n=c.chains.get(r)?.accountState;if(n)return n[e]},getNetworkProp(e,t){let r=c.chains.get(t)?.networkState;if(r)return r[e]},getRequestedCaipNetworks(e){let t=c.chains.get(e),{approvedCaipNetworkIds:r=[],requestedCaipNetworks:n=[]}=t?.networkState||{};return g.sortRequestedNetworks(r,n)},getAllRequestedCaipNetworks(){let e=[];return c.chains.forEach(t=>{let r=s.getRequestedCaipNetworks(t.namespace);e.push(...r)}),e},setRequestedCaipNetworks(e,t){s.setAdapterNetworkState(t,{requestedCaipNetworks:e});let n=s.getAllRequestedCaipNetworks().map(a=>a.chainNamespace),o=Array.from(new Set(n));w.filterByNamespaces(o)},getAllApprovedCaipNetworkIds(){let e=[];return c.chains.forEach(t=>{let r=s.getApprovedCaipNetworkIds(t.namespace);e.push(...r)}),e},getActiveCaipNetwork(){return c.activeCaipNetwork},getActiveCaipAddress(){return c.activeCaipAddress},getApprovedCaipNetworkIds(e){return c.chains.get(e)?.networkState?.approvedCaipNetworkIds||[]},async setApprovedCaipNetworksData(e){let r=await s.getNetworkControllerClient()?.getApprovedCaipNetworksData();s.setAdapterNetworkState(e,{approvedCaipNetworkIds:r?.approvedCaipNetworkIds,supportsAllNetworks:r?.supportsAllNetworks})},checkIfSupportedNetwork(e,t){let r=t||c.activeCaipNetwork,n=s.getRequestedCaipNetworks(e);return n.length?n?.some(o=>o.id===r?.id):!0},checkIfSupportedChainId(e){return c.activeChain?s.getRequestedCaipNetworks(c.activeChain)?.some(r=>r.id===e):!0},setSmartAccountEnabledNetworks(e,t){s.setAdapterNetworkState(t,{smartAccountEnabledNetworks:e})},checkIfSmartAccountEnabled(){let e=Xe.caipNetworkIdToNumber(c.activeCaipNetwork?.caipNetworkId),t=c.activeChain;return!t||!e?!1:!!s.getNetworkProp("smartAccountEnabledNetworks",t)?.includes(Number(e))},getActiveNetworkTokenAddress(){let e=c.activeCaipNetwork?.chainNamespace||"eip155",t=c.activeCaipNetwork?.id||1,r=q.NATIVE_TOKEN_ADDRESS[e];return`${e}:${t}:${r}`},showUnsupportedChainUI(){j.open({view:"UnsupportedChain"})},checkIfNamesSupported(){let e=c.activeCaipNetwork;return!!(e?.chainNamespace&&q.NAMES_SUPPORTED_CHAIN_NAMESPACES.includes(e.chainNamespace))},resetNetwork(e){s.setAdapterNetworkState(e,{approvedCaipNetworkIds:void 0,supportsAllNetworks:!0,smartAccountEnabledNetworks:[]})},resetAccount(e){let t=e;if(!t)throw new Error("Chain is required to set account prop");c.activeCaipAddress=void 0,s.setChainAccountData(t,{smartAccountDeployed:!1,currentTab:0,caipAddress:void 0,address:void 0,balance:void 0,balanceSymbol:void 0,profileName:void 0,profileImage:void 0,addressExplorerUrl:void 0,tokenBalance:[],connectedWalletInfo:void 0,preferredAccountTypes:void 0,socialProvider:void 0,socialWindow:void 0,farcasterUrl:void 0,allAccounts:[],user:void 0,status:"disconnected"}),w.removeConnectorId(t)},setIsSwitchingNamespace(e){c.isSwitchingNamespace=e},getFirstCaipNetworkSupportsAuthConnector(){let e=[],t;if(c.chains.forEach(r=>{B.AUTH_CONNECTOR_SUPPORTED_CHAINS.find(n=>n===r.namespace)&&r.namespace&&e.push(r.namespace)}),e.length>0){let r=e[0];return t=r?c.chains.get(r)?.caipNetworks?.[0]:void 0,t}},getAccountData(e){return e?s.state.chains.get(e)?.accountState:_.state},getNetworkData(e){let t=e||c.activeChain;if(t)return s.state.chains.get(t)?.networkState},getCaipNetworkByNamespace(e,t){if(!e)return;let r=s.state.chains.get(e),n=r?.caipNetworks?.find(o=>o.id===t);return n||r?.networkState?.caipNetwork||r?.caipNetworks?.[0]},getRequestedCaipNetworkIds(){let e=w.state.filterByNamespace;return(e?[c.chains.get(e)]:Array.from(c.chains.values())).flatMap(r=>r?.caipNetworks||[]).map(r=>r.caipNetworkId)},getCaipNetworks(e){return e?s.getRequestedCaipNetworks(e):s.getAllRequestedCaipNetworks()}},s=M(ir);var cr=g.getApiUrl(),Q=new ie({baseUrl:cr,clientId:null}),lr=40,It=4,ur=20,N=C({promises:{},page:1,count:0,featured:[],allFeatured:[],recommended:[],allRecommended:[],wallets:[],filteredWallets:[],search:[],isAnalyticsEnabled:!1,excludedWallets:[],isFetchingRecommendedWallets:!1}),h={state:N,subscribeKey(e,t){return R(N,e,t)},_getSdkProperties(){let{projectId:e,sdkType:t,sdkVersion:r}=E.state;return{projectId:e,st:t||"appkit",sv:r||"html-wagmi-4.2.2"}},_filterOutExtensions(e){return E.state.isUniversalProvider?e.filter(t=>!!(t.mobile_link||t.desktop_link||t.webapp_link)):e},async _fetchWalletImage(e){let t=`${Q.baseUrl}/getWalletImage/${e}`,r=await Q.getBlob({path:t,params:h._getSdkProperties()});Y.setWalletImage(e,URL.createObjectURL(r))},async _fetchNetworkImage(e){let t=`${Q.baseUrl}/public/getAssetImage/${e}`,r=await Q.getBlob({path:t,params:h._getSdkProperties()});Y.setNetworkImage(e,URL.createObjectURL(r))},async _fetchConnectorImage(e){let t=`${Q.baseUrl}/public/getAssetImage/${e}`,r=await Q.getBlob({path:t,params:h._getSdkProperties()});Y.setConnectorImage(e,URL.createObjectURL(r))},async _fetchCurrencyImage(e){let t=`${Q.baseUrl}/public/getCurrencyImage/${e}`,r=await Q.getBlob({path:t,params:h._getSdkProperties()});Y.setCurrencyImage(e,URL.createObjectURL(r))},async _fetchTokenImage(e){let t=`${Q.baseUrl}/public/getTokenImage/${e}`,r=await Q.getBlob({path:t,params:h._getSdkProperties()});Y.setTokenImage(e,URL.createObjectURL(r))},_filterWalletsByPlatform(e){return g.isMobile()?e?.filter(r=>r.mobile_link||r.id===ce.COINBASE.id?!0:s.state.activeChain==="solana"&&(r.id===ce.SOLFLARE.id||r.id===ce.PHANTOM.id)):e},async fetchProjectConfig(){return(await Q.get({path:"/appkit/v1/config",params:h._getSdkProperties()})).features},async fetchAllowedOrigins(){try{let{allowedOrigins:e}=await Q.get({path:"/projects/v1/origins",params:h._getSdkProperties()});return e}catch{return[]}},async fetchNetworkImages(){let t=s.getAllRequestedCaipNetworks()?.map(({assets:r})=>r?.imageId).filter(Boolean).filter(r=>!st.getNetworkImageById(r));t&&await Promise.allSettled(t.map(r=>h._fetchNetworkImage(r)))},async fetchConnectorImages(){let{connectors:e}=w.state,t=e.map(({imageId:r})=>r).filter(Boolean);await Promise.allSettled(t.map(r=>h._fetchConnectorImage(r)))},async fetchCurrencyImages(e=[]){await Promise.allSettled(e.map(t=>h._fetchCurrencyImage(t)))},async fetchTokenImages(e=[]){await Promise.allSettled(e.map(t=>h._fetchTokenImage(t)))},async fetchWallets(e){let t=e.exclude??[];h._getSdkProperties().sv.startsWith("html-core-")&&t.push(...Object.values(ce).map(a=>a.id));let n=await Q.get({path:"/getWallets",params:{...h._getSdkProperties(),...e,page:String(e.page),entries:String(e.entries),include:e.include?.join(","),exclude:t.join(",")}});return{data:h._filterWalletsByPlatform(n?.data)||[],count:n?.count}},async fetchFeaturedWallets(){let{featuredWalletIds:e}=E.state;if(e?.length){let t={...h._getSdkProperties(),page:1,entries:e?.length??It,include:e},{data:r}=await h.fetchWallets(t),n=[...r].sort((a,i)=>e.indexOf(a.id)-e.indexOf(i.id)),o=n.map(a=>a.image_id).filter(Boolean);await Promise.allSettled(o.map(a=>h._fetchWalletImage(a))),N.featured=n,N.allFeatured=n}},async fetchRecommendedWallets(){try{N.isFetchingRecommendedWallets=!0;let{includeWalletIds:e,excludeWalletIds:t,featuredWalletIds:r}=E.state,n=[...t??[],...r??[]].filter(Boolean),o=s.getRequestedCaipNetworkIds().join(","),a={page:1,entries:It,include:e,exclude:n,chains:o},{data:i,count:u}=await h.fetchWallets(a),v=m.getRecentWallets(),l=i.map($=>$.image_id).filter(Boolean),S=v.map($=>$.image_id).filter(Boolean);await Promise.allSettled([...l,...S].map($=>h._fetchWalletImage($))),N.recommended=i,N.allRecommended=i,N.count=u??0}catch{}finally{N.isFetchingRecommendedWallets=!1}},async fetchWalletsByPage({page:e}){let{includeWalletIds:t,excludeWalletIds:r,featuredWalletIds:n}=E.state,o=s.getRequestedCaipNetworkIds().join(","),a=[...N.recommended.map(({id:S})=>S),...r??[],...n??[]].filter(Boolean),i={page:e,entries:lr,include:t,exclude:a,chains:o},{data:u,count:v}=await h.fetchWallets(i),l=u.slice(0,ur).map(S=>S.image_id).filter(Boolean);await Promise.allSettled(l.map(S=>h._fetchWalletImage(S))),N.wallets=g.uniqueBy([...N.wallets,...h._filterOutExtensions(u)],"id").filter(S=>S.chains?.some($=>o.includes($))),N.count=v>N.count?v:N.count,N.page=e},async initializeExcludedWallets({ids:e}){let t={page:1,entries:e.length,include:e},{data:r}=await h.fetchWallets(t);r&&r.forEach(n=>{N.excludedWallets.push({rdns:n.rdns,name:n.name})})},async searchWallet({search:e,badge:t}){let{includeWalletIds:r,excludeWalletIds:n}=E.state,o=s.getRequestedCaipNetworkIds().join(",");N.search=[];let a={page:1,entries:100,search:e?.trim(),badge_type:t,include:r,exclude:n,chains:o},{data:i}=await h.fetchWallets(a);H.sendEvent({type:"track",event:"SEARCH_WALLET",properties:{badge:t??"",search:e??""}});let u=i.map(v=>v.image_id).filter(Boolean);await Promise.allSettled([...u.map(v=>h._fetchWalletImage(v)),g.wait(300)]),N.search=h._filterOutExtensions(i)},initPromise(e,t){let r=N.promises[e];return r||(N.promises[e]=t())},prefetch({fetchConnectorImages:e=!0,fetchFeaturedWallets:t=!0,fetchRecommendedWallets:r=!0,fetchNetworkImages:n=!0}={}){let o=[e&&h.initPromise("connectorImages",h.fetchConnectorImages),t&&h.initPromise("featuredWallets",h.fetchFeaturedWallets),r&&h.initPromise("recommendedWallets",h.fetchRecommendedWallets),n&&h.initPromise("networkImages",h.fetchNetworkImages)].filter(Boolean);return Promise.allSettled(o)},prefetchAnalyticsConfig(){E.state.features?.analytics&&h.fetchAnalyticsConfig()},async fetchAnalyticsConfig(){try{let{isAnalyticsEnabled:e}=await Q.get({path:"/getAnalyticsConfig",params:h._getSdkProperties()});E.setFeatures({analytics:e})}catch{E.setFeatures({analytics:!1})}},filterByNamespaces(e){if(!e?.length){N.featured=N.allFeatured,N.recommended=N.allRecommended;return}let t=s.getRequestedCaipNetworkIds().join(",");N.featured=N.allFeatured.filter(r=>r.chains?.some(n=>t.includes(n))),N.recommended=N.allRecommended.filter(r=>r.chains?.some(n=>t.includes(n))),N.filteredWallets=N.wallets.filter(r=>r.chains?.some(n=>t.includes(n)))},clearFilterByNamespaces(){N.filteredWallets=[]},setFilterByNamespace(e){if(!e){N.featured=N.allFeatured,N.recommended=N.allRecommended;return}let t=s.getRequestedCaipNetworkIds().join(",");N.featured=N.allFeatured.filter(r=>r.chains?.some(n=>t.includes(n))),N.recommended=N.allRecommended.filter(r=>r.chains?.some(n=>t.includes(n))),N.filteredWallets=N.wallets.filter(r=>r.chains?.some(n=>t.includes(n)))}};var dr=xt(Ut());var mr="wc",hr="universal_provider",ti=`${mr}@2:${hr}:`,fr="https://rpc.walletconnect.org/v1/";var ri=`${fr}bundler`;var xe={getSIWX(){return E.state.siwx},async initializeIfEnabled(){let e=E.state.siwx,t=s.getActiveCaipAddress();if(!(e&&t))return;let[r,n,o]=t.split(":");if(s.checkIfSupportedNetwork(r))try{if((await e.getSessions(`${r}:${n}`,o)).length)return;await j.open({view:"SIWXSignMessage"})}catch(a){console.error("SIWXUtil:initializeIfEnabled",a),H.sendEvent({type:"track",event:"SIWX_AUTH_ERROR",properties:this.getSIWXEventProperties()}),await A._getClient()?.disconnect().catch(console.error),f.reset("Connect"),G.showError("A problem occurred while trying initialize authentication")}},async requestSignMessage(){let e=E.state.siwx,t=g.getPlainAddress(s.getActiveCaipAddress()),r=s.getActiveCaipNetwork(),n=A._getClient();if(!e)throw new Error("SIWX is not enabled");if(!t)throw new Error("No ActiveCaipAddress found");if(!r)throw new Error("No ActiveCaipNetwork or client found");if(!n)throw new Error("No ConnectionController client found");try{let o=await e.createMessage({chainId:r.caipNetworkId,accountAddress:t}),a=o.toString();w.getConnectorId(r.chainNamespace)===B.CONNECTOR_ID.AUTH&&f.pushTransactionStack({});let u=await n.signMessage(a);await e.addSession({data:o,message:a,signature:u}),j.close(),H.sendEvent({type:"track",event:"SIWX_AUTH_SUCCESS",properties:this.getSIWXEventProperties()})}catch(o){let a=this.getSIWXEventProperties();(!j.state.open||f.state.view==="ApproveTransaction")&&await j.open({view:"SIWXSignMessage"}),a.isSmartAccount?G.showError("This application might not support Smart Accounts"):G.showError("Signature declined"),H.sendEvent({type:"track",event:"SIWX_AUTH_ERROR",properties:a}),console.error("SWIXUtil:requestSignMessage",o)}},async cancelSignMessage(){try{this.getSIWX()?.getRequired?.()?await A.disconnect():j.close(),f.reset("Connect"),H.sendEvent({event:"CLICK_CANCEL_SIWX",type:"track",properties:this.getSIWXEventProperties()})}catch(e){console.error("SIWXUtil:cancelSignMessage",e)}},async getSessions(){let e=E.state.siwx,t=g.getPlainAddress(s.getActiveCaipAddress()),r=s.getActiveCaipNetwork();return e&&t&&r?e.getSessions(r.caipNetworkId,t):[]},async isSIWXCloseDisabled(){let e=this.getSIWX();if(e){let t=f.state.view==="ApproveTransaction",r=f.state.view==="SIWXSignMessage";if(t||r)return e.getRequired?.()&&(await this.getSessions()).length===0}return!1},async universalProviderAuthenticate({universalProvider:e,chains:t,methods:r}){let n=xe.getSIWX(),o=new Set(t.map(u=>u.split(":")[0]));if(!n||o.size!==1||!o.has("eip155"))return!1;let a=await n.createMessage({chainId:s.getActiveCaipNetwork()?.caipNetworkId||"",accountAddress:""}),i=await e.authenticate({nonce:a.nonce,domain:a.domain,uri:a.uri,exp:a.expirationTime,iat:a.issuedAt,nbf:a.notBefore,requestId:a.requestId,version:a.version,resources:a.resources,statement:a.statement,chainId:a.chainId,methods:r,chains:[a.chainId,...t.filter(u=>u!==a.chainId)]});if(G.showLoading("Authenticating...",{autoClose:!1}),_.setConnectedWalletInfo({...i.session.peer.metadata,name:i.session.peer.metadata.name,icon:i.session.peer.metadata.icons?.[0],type:"WALLET_CONNECT"},Array.from(o)[0]),i?.auths?.length){let u=i.auths.map(v=>{let l=e.client.formatAuthMessage({request:v.p,iss:v.p.iss});return{data:{...v.p,accountAddress:v.p.iss.split(":").slice(-1).join(""),chainId:v.p.iss.split(":").slice(2,4).join(":"),uri:v.p.aud,version:v.p.version||a.version,expirationTime:v.p.exp,issuedAt:v.p.iat,notBefore:v.p.nbf},message:l,signature:v.s.s,cacao:v}});try{await n.setSessions(u),H.sendEvent({type:"track",event:"SIWX_AUTH_SUCCESS",properties:xe.getSIWXEventProperties()})}catch(v){throw console.error("SIWX:universalProviderAuth - failed to set sessions",v),H.sendEvent({type:"track",event:"SIWX_AUTH_ERROR",properties:xe.getSIWXEventProperties()}),await e.disconnect().catch(console.error),v}finally{G.hide()}}return!0},getSIWXEventProperties(){let e=s.state.activeChain;return{network:s.state.activeCaipNetwork?.caipNetworkId||"",isSmartAccount:_.state.preferredAccountTypes?.[e]===fe.ACCOUNT_TYPES.SMART_ACCOUNT}},async clearSessions(){let e=this.getSIWX();e&&await e.setSessions([])}};var wr={isUnsupportedChainView(){return f.state.view==="UnsupportedChain"||f.state.view==="SwitchNetwork"&&f.state.history.includes("UnsupportedChain")},async safeClose(){if(this.isUnsupportedChainView()){j.shake();return}if(await xe.isSIWXCloseDisabled()){j.shake();return}j.close()}};var He={id:"2b92315d-eab7-5bef-84fa-089a131333f5",name:"USD Coin",symbol:"USDC",networks:[{name:"ethereum-mainnet",display_name:"Ethereum",chain_id:"1",contract_address:"0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"},{name:"polygon-mainnet",display_name:"Polygon",chain_id:"137",contract_address:"0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"}]},ut={id:"USD",payment_method_limits:[{id:"card",min:"10.00",max:"7500.00"},{id:"ach_bank_account",min:"10.00",max:"25000.00"}]},gr={providers:et,selectedProvider:null,error:null,purchaseCurrency:He,paymentCurrency:ut,purchaseCurrencies:[He],paymentCurrencies:[],quotesLoading:!1},P=C(gr),Cr={state:P,subscribe(e){return D(P,()=>e(P))},subscribeKey(e,t){return R(P,e,t)},setSelectedProvider(e){if(e&&e.name==="meld"){let t=s.state.activeChain===B.CHAIN.SOLANA?"SOL":"USDC",r=_.state.address??"",n=new URL(e.url);n.searchParams.append("publicKey",wt),n.searchParams.append("destinationCurrencyCode",t),n.searchParams.append("walletAddress",r),n.searchParams.append("externalCustomerId",E.state.projectId),P.selectedProvider={...e,url:n.toString()}}else P.selectedProvider=e},setOnrampProviders(e){if(Array.isArray(e)&&e.every(t=>typeof t=="string")){let t=e,r=et.filter(n=>t.includes(n.name));P.providers=r}else P.providers=[]},setPurchaseCurrency(e){P.purchaseCurrency=e},setPaymentCurrency(e){P.paymentCurrency=e},setPurchaseAmount(e){pt.state.purchaseAmount=e},setPaymentAmount(e){pt.state.paymentAmount=e},async getAvailableCurrencies(){let e=await p.getOnrampOptions();P.purchaseCurrencies=e.purchaseCurrencies,P.paymentCurrencies=e.paymentCurrencies,P.paymentCurrency=e.paymentCurrencies[0]||ut,P.purchaseCurrency=e.purchaseCurrencies[0]||He,await h.fetchCurrencyImages(e.paymentCurrencies.map(t=>t.id)),await h.fetchTokenImages(e.purchaseCurrencies.map(t=>t.symbol))},async getQuote(){P.quotesLoading=!0;try{let e=await p.getOnrampQuote({purchaseCurrency:P.purchaseCurrency,paymentCurrency:P.paymentCurrency,amount:P.paymentAmount?.toString()||"0",network:P.purchaseCurrency?.symbol});return P.quotesLoading=!1,P.purchaseAmount=Number(e?.purchaseAmount.amount),e}catch(e){return P.error=e.message,P.quotesLoading=!1,null}finally{P.quotesLoading=!1}},resetState(){P.selectedProvider=null,P.error=null,P.purchaseCurrency=He,P.paymentCurrency=ut,P.purchaseCurrencies=[He],P.paymentCurrencies=[],P.paymentAmount=void 0,P.purchaseAmount=void 0,P.quotesLoading=!1}},pt=M(Cr);var le=C({message:"",open:!1,triggerRect:{width:0,height:0,top:0,left:0},variant:"shade"}),br={state:le,subscribe(e){return D(le,()=>e(le))},subscribeKey(e,t){return R(le,e,t)},showTooltip({message:e,triggerRect:t,variant:r}){le.open=!0,le.message=e,le.triggerRect=t,le.variant=r},hide(){le.open=!1,le.message="",le.triggerRect={width:0,height:0,top:0,left:0}}},Er=M(br);var Tt={convertEVMChainIdToCoinType(e){if(e>=2147483648)throw new Error("Invalid chainId");return(2147483648|e)>>>0}};var oe=C({suggestions:[],loading:!1}),vr={state:oe,subscribe(e){return D(oe,()=>e(oe))},subscribeKey(e,t){return R(oe,e,t)},async resolveName(e){try{return await p.lookupEnsName(e)}catch(t){let r=t;throw new Error(r?.reasons?.[0]?.description||"Error resolving name")}},async isNameRegistered(e){try{return await p.lookupEnsName(e),!0}catch{return!1}},async getSuggestions(e){try{oe.loading=!0,oe.suggestions=[];let t=await p.getEnsNameSuggestions(e);return oe.suggestions=t.suggestions.map(r=>({...r,name:r.name}))||[],oe.suggestions}catch(t){let r=Ge.parseEnsApiError(t,"Error fetching name suggestions");throw new Error(r)}finally{oe.loading=!1}},async getNamesForAddress(e){try{if(!s.state.activeCaipNetwork)return[];let r=m.getEnsFromCacheForAddress(e);if(r)return r;let n=await p.reverseLookupEnsName({address:e});return m.updateEnsCache({address:e,ens:n,timestamp:Date.now()}),n}catch(t){let r=Ge.parseEnsApiError(t,"Error fetching names for address");throw new Error(r)}},async registerName(e){let t=s.state.activeCaipNetwork;if(!t)throw new Error("Network not found");let r=_.state.address,n=w.getAuthConnector();if(!r||!n)throw new Error("Address or auth connector not found");oe.loading=!0;try{let o=JSON.stringify({name:e,attributes:{},timestamp:Math.floor(Date.now()/1e3)});f.pushTransactionStack({onCancel(){f.replace("RegisterAccountName")}});let a=await A.signMessage(o);oe.loading=!1;let i=t.id;if(!i)throw new Error("Network not found");let u=Tt.convertEVMChainIdToCoinType(Number(i));await p.registerEnsName({coinType:u,address:r,signature:a,message:o}),_.setProfileName(e,t.chainNamespace),f.replace("RegisterAccountNameSuccess")}catch(o){let a=Ge.parseEnsApiError(o,`Error registering name ${e}`);throw f.replace("RegisterAccountName"),new Error(a)}finally{oe.loading=!1}},validateName(e){return/^[a-zA-Z0-9-]{4,}$/u.test(e)},parseEnsApiError(e,t){return e?.reasons?.[0]?.description||t}},Ge=M(vr);var Fe,Ee,ve;function Ar(e,t){Fe=document.createElement("style"),Ee=document.createElement("style"),ve=document.createElement("style"),Fe.textContent=Ue(e).core.cssText,Ee.textContent=Ue(e).dark.cssText,ve.textContent=Ue(e).light.cssText,document.head.appendChild(Fe),document.head.appendChild(Ee),document.head.appendChild(ve),Pt(t)}function Pt(e){Ee&&ve&&(e==="light"?(Ee.removeAttribute("media"),ve.media="enabled"):(ve.removeAttribute("media"),Ee.media="enabled"))}function Sr(e){Fe&&Ee&&ve&&(Fe.textContent=Ue(e).core.cssText,Ee.textContent=Ue(e).dark.cssText,ve.textContent=Ue(e).light.cssText)}function Ue(e){return{core:Se`
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
      @keyframes w3m-shake {
        0% {
          transform: scale(1) rotate(0deg);
        }
        20% {
          transform: scale(1) rotate(-1deg);
        }
        40% {
          transform: scale(1) rotate(1.5deg);
        }
        60% {
          transform: scale(1) rotate(-1.5deg);
        }
        80% {
          transform: scale(1) rotate(1deg);
        }
        100% {
          transform: scale(1) rotate(0deg);
        }
      }
      @keyframes w3m-iframe-fade-out {
        0% {
          opacity: 1;
        }
        100% {
          opacity: 0;
        }
      }
      @keyframes w3m-iframe-zoom-in {
        0% {
          transform: translateY(50px);
          opacity: 0;
        }
        100% {
          transform: translateY(0px);
          opacity: 1;
        }
      }
      @keyframes w3m-iframe-zoom-in-mobile {
        0% {
          transform: scale(0.95);
          opacity: 0;
        }
        100% {
          transform: scale(1);
          opacity: 1;
        }
      }
      :root {
        --w3m-modal-width: 360px;
        --w3m-color-mix-strength: ${te(e?.["--w3m-color-mix-strength"]?`${e["--w3m-color-mix-strength"]}%`:"0%")};
        --w3m-font-family: ${te(e?.["--w3m-font-family"]||"Inter, Segoe UI, Roboto, Oxygen, Ubuntu, Cantarell, Fira Sans, Droid Sans, Helvetica Neue, sans-serif;")};
        --w3m-font-size-master: ${te(e?.["--w3m-font-size-master"]||"10px")};
        --w3m-border-radius-master: ${te(e?.["--w3m-border-radius-master"]||"4px")};
        --w3m-z-index: ${te(e?.["--w3m-z-index"]||999)};

        --wui-font-family: var(--w3m-font-family);

        --wui-font-size-mini: calc(var(--w3m-font-size-master) * 0.8);
        --wui-font-size-micro: var(--w3m-font-size-master);
        --wui-font-size-tiny: calc(var(--w3m-font-size-master) * 1.2);
        --wui-font-size-small: calc(var(--w3m-font-size-master) * 1.4);
        --wui-font-size-paragraph: calc(var(--w3m-font-size-master) * 1.6);
        --wui-font-size-medium: calc(var(--w3m-font-size-master) * 1.8);
        --wui-font-size-large: calc(var(--w3m-font-size-master) * 2);
        --wui-font-size-title-6: calc(var(--w3m-font-size-master) * 2.2);
        --wui-font-size-medium-title: calc(var(--w3m-font-size-master) * 2.4);
        --wui-font-size-2xl: calc(var(--w3m-font-size-master) * 4);

        --wui-border-radius-5xs: var(--w3m-border-radius-master);
        --wui-border-radius-4xs: calc(var(--w3m-border-radius-master) * 1.5);
        --wui-border-radius-3xs: calc(var(--w3m-border-radius-master) * 2);
        --wui-border-radius-xxs: calc(var(--w3m-border-radius-master) * 3);
        --wui-border-radius-xs: calc(var(--w3m-border-radius-master) * 4);
        --wui-border-radius-s: calc(var(--w3m-border-radius-master) * 5);
        --wui-border-radius-m: calc(var(--w3m-border-radius-master) * 7);
        --wui-border-radius-l: calc(var(--w3m-border-radius-master) * 9);
        --wui-border-radius-3xl: calc(var(--w3m-border-radius-master) * 20);

        --wui-font-weight-light: 400;
        --wui-font-weight-regular: 500;
        --wui-font-weight-medium: 600;
        --wui-font-weight-bold: 700;

        --wui-letter-spacing-2xl: -1.6px;
        --wui-letter-spacing-medium-title: -0.96px;
        --wui-letter-spacing-title-6: -0.88px;
        --wui-letter-spacing-large: -0.8px;
        --wui-letter-spacing-medium: -0.72px;
        --wui-letter-spacing-paragraph: -0.64px;
        --wui-letter-spacing-small: -0.56px;
        --wui-letter-spacing-tiny: -0.48px;
        --wui-letter-spacing-micro: -0.2px;
        --wui-letter-spacing-mini: -0.16px;

        --wui-spacing-0: 0px;
        --wui-spacing-4xs: 2px;
        --wui-spacing-3xs: 4px;
        --wui-spacing-xxs: 6px;
        --wui-spacing-2xs: 7px;
        --wui-spacing-xs: 8px;
        --wui-spacing-1xs: 10px;
        --wui-spacing-s: 12px;
        --wui-spacing-m: 14px;
        --wui-spacing-l: 16px;
        --wui-spacing-2l: 18px;
        --wui-spacing-xl: 20px;
        --wui-spacing-xxl: 24px;
        --wui-spacing-2xl: 32px;
        --wui-spacing-3xl: 40px;
        --wui-spacing-4xl: 90px;
        --wui-spacing-5xl: 95px;

        --wui-icon-box-size-xxs: 14px;
        --wui-icon-box-size-xs: 20px;
        --wui-icon-box-size-sm: 24px;
        --wui-icon-box-size-md: 32px;
        --wui-icon-box-size-mdl: 36px;
        --wui-icon-box-size-lg: 40px;
        --wui-icon-box-size-2lg: 48px;
        --wui-icon-box-size-xl: 64px;

        --wui-icon-size-inherit: inherit;
        --wui-icon-size-xxs: 10px;
        --wui-icon-size-xs: 12px;
        --wui-icon-size-sm: 14px;
        --wui-icon-size-md: 16px;
        --wui-icon-size-mdl: 18px;
        --wui-icon-size-lg: 20px;
        --wui-icon-size-xl: 24px;
        --wui-icon-size-xxl: 28px;

        --wui-wallet-image-size-inherit: inherit;
        --wui-wallet-image-size-sm: 40px;
        --wui-wallet-image-size-md: 56px;
        --wui-wallet-image-size-lg: 80px;

        --wui-visual-size-size-inherit: inherit;
        --wui-visual-size-sm: 40px;
        --wui-visual-size-md: 55px;
        --wui-visual-size-lg: 80px;

        --wui-box-size-md: 100px;
        --wui-box-size-lg: 120px;

        --wui-ease-out-power-2: cubic-bezier(0, 0, 0.22, 1);
        --wui-ease-out-power-1: cubic-bezier(0, 0, 0.55, 1);

        --wui-ease-in-power-3: cubic-bezier(0.66, 0, 1, 1);
        --wui-ease-in-power-2: cubic-bezier(0.45, 0, 1, 1);
        --wui-ease-in-power-1: cubic-bezier(0.3, 0, 1, 1);

        --wui-ease-inout-power-1: cubic-bezier(0.45, 0, 0.55, 1);

        --wui-duration-lg: 200ms;
        --wui-duration-md: 125ms;
        --wui-duration-sm: 75ms;

        --wui-path-network-sm: path(
          'M15.4 2.1a5.21 5.21 0 0 1 5.2 0l11.61 6.7a5.21 5.21 0 0 1 2.61 4.52v13.4c0 1.87-1 3.59-2.6 4.52l-11.61 6.7c-1.62.93-3.6.93-5.22 0l-11.6-6.7a5.21 5.21 0 0 1-2.61-4.51v-13.4c0-1.87 1-3.6 2.6-4.52L15.4 2.1Z'
        );

        --wui-path-network-md: path(
          'M43.4605 10.7248L28.0485 1.61089C25.5438 0.129705 22.4562 0.129705 19.9515 1.61088L4.53951 10.7248C2.03626 12.2051 0.5 14.9365 0.5 17.886V36.1139C0.5 39.0635 2.03626 41.7949 4.53951 43.2752L19.9515 52.3891C22.4562 53.8703 25.5438 53.8703 28.0485 52.3891L43.4605 43.2752C45.9637 41.7949 47.5 39.0635 47.5 36.114V17.8861C47.5 14.9365 45.9637 12.2051 43.4605 10.7248Z'
        );

        --wui-path-network-lg: path(
          'M78.3244 18.926L50.1808 2.45078C45.7376 -0.150261 40.2624 -0.150262 35.8192 2.45078L7.6756 18.926C3.23322 21.5266 0.5 26.3301 0.5 31.5248V64.4752C0.5 69.6699 3.23322 74.4734 7.6756 77.074L35.8192 93.5492C40.2624 96.1503 45.7376 96.1503 50.1808 93.5492L78.3244 77.074C82.7668 74.4734 85.5 69.6699 85.5 64.4752V31.5248C85.5 26.3301 82.7668 21.5266 78.3244 18.926Z'
        );

        --wui-width-network-sm: 36px;
        --wui-width-network-md: 48px;
        --wui-width-network-lg: 86px;

        --wui-height-network-sm: 40px;
        --wui-height-network-md: 54px;
        --wui-height-network-lg: 96px;

        --wui-icon-size-network-xs: 12px;
        --wui-icon-size-network-sm: 16px;
        --wui-icon-size-network-md: 24px;
        --wui-icon-size-network-lg: 42px;

        --wui-color-inherit: inherit;

        --wui-color-inverse-100: #fff;
        --wui-color-inverse-000: #000;

        --wui-cover: rgba(20, 20, 20, 0.8);

        --wui-color-modal-bg: var(--wui-color-modal-bg-base);

        --wui-color-accent-100: var(--wui-color-accent-base-100);
        --wui-color-accent-090: var(--wui-color-accent-base-090);
        --wui-color-accent-080: var(--wui-color-accent-base-080);

        --wui-color-success-100: var(--wui-color-success-base-100);
        --wui-color-success-125: var(--wui-color-success-base-125);

        --wui-color-warning-100: var(--wui-color-warning-base-100);

        --wui-color-error-100: var(--wui-color-error-base-100);
        --wui-color-error-125: var(--wui-color-error-base-125);

        --wui-color-blue-100: var(--wui-color-blue-base-100);
        --wui-color-blue-90: var(--wui-color-blue-base-90);

        --wui-icon-box-bg-error-100: var(--wui-icon-box-bg-error-base-100);
        --wui-icon-box-bg-blue-100: var(--wui-icon-box-bg-blue-base-100);
        --wui-icon-box-bg-success-100: var(--wui-icon-box-bg-success-base-100);
        --wui-icon-box-bg-inverse-100: var(--wui-icon-box-bg-inverse-base-100);

        --wui-all-wallets-bg-100: var(--wui-all-wallets-bg-100);

        --wui-avatar-border: var(--wui-avatar-border-base);

        --wui-thumbnail-border: var(--wui-thumbnail-border-base);

        --wui-wallet-button-bg: var(--wui-wallet-button-bg-base);

        --wui-box-shadow-blue: var(--wui-color-accent-glass-020);
      }

      @supports (background: color-mix(in srgb, white 50%, black)) {
        :root {
          --wui-color-modal-bg: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-modal-bg-base)
          );

          --wui-box-shadow-blue: color-mix(in srgb, var(--wui-color-accent-100) 20%, transparent);

          --wui-color-accent-100: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 100%,
            transparent
          );
          --wui-color-accent-090: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 90%,
            transparent
          );
          --wui-color-accent-080: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 80%,
            transparent
          );
          --wui-color-accent-glass-090: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 90%,
            transparent
          );
          --wui-color-accent-glass-080: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 80%,
            transparent
          );
          --wui-color-accent-glass-020: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 20%,
            transparent
          );
          --wui-color-accent-glass-015: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 15%,
            transparent
          );
          --wui-color-accent-glass-010: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 10%,
            transparent
          );
          --wui-color-accent-glass-005: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 5%,
            transparent
          );
          --wui-color-accent-002: color-mix(
            in srgb,
            var(--wui-color-accent-base-100) 2%,
            transparent
          );

          --wui-color-fg-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-100)
          );
          --wui-color-fg-125: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-125)
          );
          --wui-color-fg-150: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-150)
          );
          --wui-color-fg-175: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-175)
          );
          --wui-color-fg-200: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-200)
          );
          --wui-color-fg-225: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-225)
          );
          --wui-color-fg-250: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-250)
          );
          --wui-color-fg-275: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-275)
          );
          --wui-color-fg-300: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-300)
          );
          --wui-color-fg-325: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-325)
          );
          --wui-color-fg-350: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-fg-350)
          );

          --wui-color-bg-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-100)
          );
          --wui-color-bg-125: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-125)
          );
          --wui-color-bg-150: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-150)
          );
          --wui-color-bg-175: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-175)
          );
          --wui-color-bg-200: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-200)
          );
          --wui-color-bg-225: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-225)
          );
          --wui-color-bg-250: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-250)
          );
          --wui-color-bg-275: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-275)
          );
          --wui-color-bg-300: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-300)
          );
          --wui-color-bg-325: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-325)
          );
          --wui-color-bg-350: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-bg-350)
          );

          --wui-color-success-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-success-base-100)
          );
          --wui-color-success-125: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-success-base-125)
          );

          --wui-color-warning-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-warning-base-100)
          );

          --wui-color-error-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-error-base-100)
          );
          --wui-color-blue-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-blue-base-100)
          );
          --wui-color-blue-90: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-blue-base-90)
          );
          --wui-color-error-125: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-color-error-base-125)
          );

          --wui-icon-box-bg-error-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-icon-box-bg-error-base-100)
          );
          --wui-icon-box-bg-accent-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-icon-box-bg-blue-base-100)
          );
          --wui-icon-box-bg-success-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-icon-box-bg-success-base-100)
          );
          --wui-icon-box-bg-inverse-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-icon-box-bg-inverse-base-100)
          );

          --wui-all-wallets-bg-100: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-all-wallets-bg-100)
          );

          --wui-avatar-border: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-avatar-border-base)
          );

          --wui-thumbnail-border: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-thumbnail-border-base)
          );

          --wui-wallet-button-bg: color-mix(
            in srgb,
            var(--w3m-color-mix) var(--w3m-color-mix-strength),
            var(--wui-wallet-button-bg-base)
          );
        }
      }
    `,light:Se`
      :root {
        --w3m-color-mix: ${te(e?.["--w3m-color-mix"]||"#fff")};
        --w3m-accent: ${te(re(e,"dark")["--w3m-accent"])};
        --w3m-default: #fff;

        --wui-color-modal-bg-base: ${te(re(e,"dark")["--w3m-background"])};
        --wui-color-accent-base-100: var(--w3m-accent);

        --wui-color-blueberry-100: hsla(230, 100%, 67%, 1);
        --wui-color-blueberry-090: hsla(231, 76%, 61%, 1);
        --wui-color-blueberry-080: hsla(230, 59%, 55%, 1);
        --wui-color-blueberry-050: hsla(231, 100%, 70%, 0.1);

        --wui-color-fg-100: #e4e7e7;
        --wui-color-fg-125: #d0d5d5;
        --wui-color-fg-150: #a8b1b1;
        --wui-color-fg-175: #a8b0b0;
        --wui-color-fg-200: #949e9e;
        --wui-color-fg-225: #868f8f;
        --wui-color-fg-250: #788080;
        --wui-color-fg-275: #788181;
        --wui-color-fg-300: #6e7777;
        --wui-color-fg-325: #9a9a9a;
        --wui-color-fg-350: #363636;

        --wui-color-bg-100: #141414;
        --wui-color-bg-125: #191a1a;
        --wui-color-bg-150: #1e1f1f;
        --wui-color-bg-175: #222525;
        --wui-color-bg-200: #272a2a;
        --wui-color-bg-225: #2c3030;
        --wui-color-bg-250: #313535;
        --wui-color-bg-275: #363b3b;
        --wui-color-bg-300: #3b4040;
        --wui-color-bg-325: #252525;
        --wui-color-bg-350: #ffffff;

        --wui-color-success-base-100: #26d962;
        --wui-color-success-base-125: #30a46b;

        --wui-color-warning-base-100: #f3a13f;

        --wui-color-error-base-100: #f25a67;
        --wui-color-error-base-125: #df4a34;

        --wui-color-blue-base-100: rgba(102, 125, 255, 1);
        --wui-color-blue-base-90: rgba(102, 125, 255, 0.9);

        --wui-color-success-glass-001: rgba(38, 217, 98, 0.01);
        --wui-color-success-glass-002: rgba(38, 217, 98, 0.02);
        --wui-color-success-glass-005: rgba(38, 217, 98, 0.05);
        --wui-color-success-glass-010: rgba(38, 217, 98, 0.1);
        --wui-color-success-glass-015: rgba(38, 217, 98, 0.15);
        --wui-color-success-glass-020: rgba(38, 217, 98, 0.2);
        --wui-color-success-glass-025: rgba(38, 217, 98, 0.25);
        --wui-color-success-glass-030: rgba(38, 217, 98, 0.3);
        --wui-color-success-glass-060: rgba(38, 217, 98, 0.6);
        --wui-color-success-glass-080: rgba(38, 217, 98, 0.8);

        --wui-color-success-glass-reown-020: rgba(48, 164, 107, 0.2);

        --wui-color-warning-glass-reown-020: rgba(243, 161, 63, 0.2);

        --wui-color-error-glass-001: rgba(242, 90, 103, 0.01);
        --wui-color-error-glass-002: rgba(242, 90, 103, 0.02);
        --wui-color-error-glass-005: rgba(242, 90, 103, 0.05);
        --wui-color-error-glass-010: rgba(242, 90, 103, 0.1);
        --wui-color-error-glass-015: rgba(242, 90, 103, 0.15);
        --wui-color-error-glass-020: rgba(242, 90, 103, 0.2);
        --wui-color-error-glass-025: rgba(242, 90, 103, 0.25);
        --wui-color-error-glass-030: rgba(242, 90, 103, 0.3);
        --wui-color-error-glass-060: rgba(242, 90, 103, 0.6);
        --wui-color-error-glass-080: rgba(242, 90, 103, 0.8);

        --wui-color-error-glass-reown-020: rgba(223, 74, 52, 0.2);

        --wui-color-gray-glass-001: rgba(255, 255, 255, 0.01);
        --wui-color-gray-glass-002: rgba(255, 255, 255, 0.02);
        --wui-color-gray-glass-005: rgba(255, 255, 255, 0.05);
        --wui-color-gray-glass-010: rgba(255, 255, 255, 0.1);
        --wui-color-gray-glass-015: rgba(255, 255, 255, 0.15);
        --wui-color-gray-glass-020: rgba(255, 255, 255, 0.2);
        --wui-color-gray-glass-025: rgba(255, 255, 255, 0.25);
        --wui-color-gray-glass-030: rgba(255, 255, 255, 0.3);
        --wui-color-gray-glass-060: rgba(255, 255, 255, 0.6);
        --wui-color-gray-glass-080: rgba(255, 255, 255, 0.8);
        --wui-color-gray-glass-090: rgba(255, 255, 255, 0.9);

        --wui-color-dark-glass-100: rgba(42, 42, 42, 1);

        --wui-icon-box-bg-error-base-100: #3c2426;
        --wui-icon-box-bg-blue-base-100: #20303f;
        --wui-icon-box-bg-success-base-100: #1f3a28;
        --wui-icon-box-bg-inverse-base-100: #243240;

        --wui-all-wallets-bg-100: #222b35;

        --wui-avatar-border-base: #252525;

        --wui-thumbnail-border-base: #252525;

        --wui-wallet-button-bg-base: var(--wui-color-bg-125);

        --w3m-card-embedded-shadow-color: rgb(17 17 18 / 25%);
      }
    `,dark:Se`
      :root {
        --w3m-color-mix: ${te(e?.["--w3m-color-mix"]||"#000")};
        --w3m-accent: ${te(re(e,"light")["--w3m-accent"])};
        --w3m-default: #000;

        --wui-color-modal-bg-base: ${te(re(e,"light")["--w3m-background"])};
        --wui-color-accent-base-100: var(--w3m-accent);

        --wui-color-blueberry-100: hsla(231, 100%, 70%, 1);
        --wui-color-blueberry-090: hsla(231, 97%, 72%, 1);
        --wui-color-blueberry-080: hsla(231, 92%, 74%, 1);

        --wui-color-fg-100: #141414;
        --wui-color-fg-125: #2d3131;
        --wui-color-fg-150: #474d4d;
        --wui-color-fg-175: #636d6d;
        --wui-color-fg-200: #798686;
        --wui-color-fg-225: #828f8f;
        --wui-color-fg-250: #8b9797;
        --wui-color-fg-275: #95a0a0;
        --wui-color-fg-300: #9ea9a9;
        --wui-color-fg-325: #9a9a9a;
        --wui-color-fg-350: #d0d0d0;

        --wui-color-bg-100: #ffffff;
        --wui-color-bg-125: #f5fafa;
        --wui-color-bg-150: #f3f8f8;
        --wui-color-bg-175: #eef4f4;
        --wui-color-bg-200: #eaf1f1;
        --wui-color-bg-225: #e5eded;
        --wui-color-bg-250: #e1e9e9;
        --wui-color-bg-275: #dce7e7;
        --wui-color-bg-300: #d8e3e3;
        --wui-color-bg-325: #f3f3f3;
        --wui-color-bg-350: #202020;

        --wui-color-success-base-100: #26b562;
        --wui-color-success-base-125: #30a46b;

        --wui-color-warning-base-100: #f3a13f;

        --wui-color-error-base-100: #f05142;
        --wui-color-error-base-125: #df4a34;

        --wui-color-blue-base-100: rgba(102, 125, 255, 1);
        --wui-color-blue-base-90: rgba(102, 125, 255, 0.9);

        --wui-color-success-glass-001: rgba(38, 181, 98, 0.01);
        --wui-color-success-glass-002: rgba(38, 181, 98, 0.02);
        --wui-color-success-glass-005: rgba(38, 181, 98, 0.05);
        --wui-color-success-glass-010: rgba(38, 181, 98, 0.1);
        --wui-color-success-glass-015: rgba(38, 181, 98, 0.15);
        --wui-color-success-glass-020: rgba(38, 181, 98, 0.2);
        --wui-color-success-glass-025: rgba(38, 181, 98, 0.25);
        --wui-color-success-glass-030: rgba(38, 181, 98, 0.3);
        --wui-color-success-glass-060: rgba(38, 181, 98, 0.6);
        --wui-color-success-glass-080: rgba(38, 181, 98, 0.8);

        --wui-color-success-glass-reown-020: rgba(48, 164, 107, 0.2);

        --wui-color-warning-glass-reown-020: rgba(243, 161, 63, 0.2);

        --wui-color-error-glass-001: rgba(240, 81, 66, 0.01);
        --wui-color-error-glass-002: rgba(240, 81, 66, 0.02);
        --wui-color-error-glass-005: rgba(240, 81, 66, 0.05);
        --wui-color-error-glass-010: rgba(240, 81, 66, 0.1);
        --wui-color-error-glass-015: rgba(240, 81, 66, 0.15);
        --wui-color-error-glass-020: rgba(240, 81, 66, 0.2);
        --wui-color-error-glass-025: rgba(240, 81, 66, 0.25);
        --wui-color-error-glass-030: rgba(240, 81, 66, 0.3);
        --wui-color-error-glass-060: rgba(240, 81, 66, 0.6);
        --wui-color-error-glass-080: rgba(240, 81, 66, 0.8);

        --wui-color-error-glass-reown-020: rgba(223, 74, 52, 0.2);

        --wui-icon-box-bg-error-base-100: #f4dfdd;
        --wui-icon-box-bg-blue-base-100: #d9ecfb;
        --wui-icon-box-bg-success-base-100: #daf0e4;
        --wui-icon-box-bg-inverse-base-100: #dcecfc;

        --wui-all-wallets-bg-100: #e8f1fa;

        --wui-avatar-border-base: #f3f4f4;

        --wui-thumbnail-border-base: #eaefef;

        --wui-wallet-button-bg-base: var(--wui-color-bg-125);

        --wui-color-gray-glass-001: rgba(0, 0, 0, 0.01);
        --wui-color-gray-glass-002: rgba(0, 0, 0, 0.02);
        --wui-color-gray-glass-005: rgba(0, 0, 0, 0.05);
        --wui-color-gray-glass-010: rgba(0, 0, 0, 0.1);
        --wui-color-gray-glass-015: rgba(0, 0, 0, 0.15);
        --wui-color-gray-glass-020: rgba(0, 0, 0, 0.2);
        --wui-color-gray-glass-025: rgba(0, 0, 0, 0.25);
        --wui-color-gray-glass-030: rgba(0, 0, 0, 0.3);
        --wui-color-gray-glass-060: rgba(0, 0, 0, 0.6);
        --wui-color-gray-glass-080: rgba(0, 0, 0, 0.8);
        --wui-color-gray-glass-090: rgba(0, 0, 0, 0.9);

        --wui-color-dark-glass-100: rgba(233, 233, 233, 1);

        --w3m-card-embedded-shadow-color: rgb(224 225 233 / 25%);
      }
    `}}var Nc=Se`
  *,
  *::after,
  *::before,
  :host {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-style: normal;
    text-rendering: optimizeSpeed;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    -webkit-tap-highlight-color: transparent;
    font-family: var(--wui-font-family);
    backface-visibility: hidden;
  }
`,_c=Se`
  button,
  a {
    cursor: pointer;
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
    transition:
      color var(--wui-duration-lg) var(--wui-ease-out-power-1),
      background-color var(--wui-duration-lg) var(--wui-ease-out-power-1),
      border var(--wui-duration-lg) var(--wui-ease-out-power-1),
      border-radius var(--wui-duration-lg) var(--wui-ease-out-power-1),
      box-shadow var(--wui-duration-lg) var(--wui-ease-out-power-1);
    will-change: background-color, color, border, box-shadow, border-radius;
    outline: none;
    border: none;
    column-gap: var(--wui-spacing-3xs);
    background-color: transparent;
    text-decoration: none;
  }

  wui-flex {
    transition: border-radius var(--wui-duration-lg) var(--wui-ease-out-power-1);
    will-change: border-radius;
  }

  button:disabled > wui-wallet-image,
  button:disabled > wui-all-wallets-image,
  button:disabled > wui-network-image,
  button:disabled > wui-image,
  button:disabled > wui-transaction-visual,
  button:disabled > wui-logo {
    filter: grayscale(1);
  }

  @media (hover: hover) and (pointer: fine) {
    button:hover:enabled {
      background-color: var(--wui-color-gray-glass-005);
    }

    button:active:enabled {
      background-color: var(--wui-color-gray-glass-010);
    }
  }

  button:disabled > wui-icon-box {
    opacity: 0.5;
  }

  input {
    border: none;
    outline: none;
    appearance: none;
  }
`,Ic=Se`
  .wui-color-inherit {
    color: var(--wui-color-inherit);
  }

  .wui-color-accent-100 {
    color: var(--wui-color-accent-100);
  }

  .wui-color-error-100 {
    color: var(--wui-color-error-100);
  }

  .wui-color-blue-100 {
    color: var(--wui-color-blue-100);
  }

  .wui-color-blue-90 {
    color: var(--wui-color-blue-90);
  }

  .wui-color-error-125 {
    color: var(--wui-color-error-125);
  }

  .wui-color-success-100 {
    color: var(--wui-color-success-100);
  }

  .wui-color-success-125 {
    color: var(--wui-color-success-125);
  }

  .wui-color-inverse-100 {
    color: var(--wui-color-inverse-100);
  }

  .wui-color-inverse-000 {
    color: var(--wui-color-inverse-000);
  }

  .wui-color-fg-100 {
    color: var(--wui-color-fg-100);
  }

  .wui-color-fg-200 {
    color: var(--wui-color-fg-200);
  }

  .wui-color-fg-300 {
    color: var(--wui-color-fg-300);
  }

  .wui-color-fg-325 {
    color: var(--wui-color-fg-325);
  }

  .wui-color-fg-350 {
    color: var(--wui-color-fg-350);
  }

  .wui-bg-color-inherit {
    background-color: var(--wui-color-inherit);
  }

  .wui-bg-color-blue-100 {
    background-color: var(--wui-color-accent-100);
  }

  .wui-bg-color-error-100 {
    background-color: var(--wui-color-error-100);
  }

  .wui-bg-color-error-125 {
    background-color: var(--wui-color-error-125);
  }

  .wui-bg-color-success-100 {
    background-color: var(--wui-color-success-100);
  }

  .wui-bg-color-success-125 {
    background-color: var(--wui-color-success-100);
  }

  .wui-bg-color-inverse-100 {
    background-color: var(--wui-color-inverse-100);
  }

  .wui-bg-color-inverse-000 {
    background-color: var(--wui-color-inverse-000);
  }

  .wui-bg-color-fg-100 {
    background-color: var(--wui-color-fg-100);
  }

  .wui-bg-color-fg-200 {
    background-color: var(--wui-color-fg-200);
  }

  .wui-bg-color-fg-300 {
    background-color: var(--wui-color-fg-300);
  }

  .wui-color-fg-325 {
    background-color: var(--wui-color-fg-325);
  }

  .wui-color-fg-350 {
    background-color: var(--wui-color-fg-350);
  }
`;var Rt={getSpacingStyles(e,t){if(Array.isArray(e))return e[t]?`var(--wui-spacing-${e[t]})`:void 0;if(typeof e=="string")return`var(--wui-spacing-${e})`},getFormattedDate(e){return new Intl.DateTimeFormat("en-US",{month:"short",day:"numeric"}).format(e)},getHostName(e){try{return new URL(e).hostname}catch{return""}},getTruncateString({string:e,charsStart:t,charsEnd:r,truncate:n}){return e.length<=t+r?e:n==="end"?`${e.substring(0,t)}...`:n==="start"?`...${e.substring(e.length-r)}`:`${e.substring(0,Math.floor(t))}...${e.substring(e.length-Math.floor(r))}`},generateAvatarColors(e){let r=e.toLowerCase().replace(/^0x/iu,"").replace(/[^a-f0-9]/gu,"").substring(0,6).padEnd(6,"0"),n=this.hexToRgb(r),o=getComputedStyle(document.documentElement).getPropertyValue("--w3m-border-radius-master"),i=100-3*Number(o?.replace("px","")),u=`${i}% ${i}% at 65% 40%`,v=[];for(let l=0;l<5;l+=1){let S=this.tintColor(n,.15*l);v.push(`rgb(${S[0]}, ${S[1]}, ${S[2]})`)}return`
    --local-color-1: ${v[0]};
    --local-color-2: ${v[1]};
    --local-color-3: ${v[2]};
    --local-color-4: ${v[3]};
    --local-color-5: ${v[4]};
    --local-radial-circle: ${u}
   `},hexToRgb(e){let t=parseInt(e,16),r=t>>16&255,n=t>>8&255,o=t&255;return[r,n,o]},tintColor(e,t){let[r,n,o]=e,a=Math.round(r+(255-r)*t),i=Math.round(n+(255-n)*t),u=Math.round(o+(255-o)*t);return[a,i,u]},isNumber(e){return{number:/^[0-9]+$/u}.number.test(e)},getColorTheme(e){return e||(typeof window<"u"&&window.matchMedia?window.matchMedia("(prefers-color-scheme: dark)")?.matches?"dark":"light":"dark")},splitBalance(e){let t=e.split(".");return t.length===2?[t[0],t[1]]:["0","00"]},roundNumber(e,t,r){return e.toString().length>=t?Number(e).toFixed(r):e},formatNumberToLocalString(e,t=2){return e===void 0?"0.00":typeof e=="number"?e.toLocaleString("en-US",{maximumFractionDigits:t,minimumFractionDigits:t}):parseFloat(e).toLocaleString("en-US",{maximumFractionDigits:t,minimumFractionDigits:t})}};function yr(e,t){let{kind:r,elements:n}=t;return{kind:r,elements:n,finisher(o){customElements.get(e)||customElements.define(e,o)}}}function Nr(e,t){return customElements.get(e)||customElements.define(e,t),t}function _r(e){return function(r){return typeof r=="function"?Nr(e,r):yr(e,r)}}var $c={ACCOUNT_TABS:[{label:"Tokens"},{label:"NFTs"},{label:"Activity"}],SECURE_SITE_ORIGIN:(typeof process<"u"&&typeof process.env<"u"?process.env.NEXT_PUBLIC_SECURE_SITE_ORIGIN:void 0)||"https://secure.walletconnect.org",VIEW_DIRECTION:{Next:"next",Prev:"prev"},DEFAULT_CONNECT_METHOD_ORDER:["email","social","wallet"],ANIMATION_DURATIONS:{HeaderText:120,ModalHeight:150,ViewTransition:150}};export{B as a,Xe as b,Mt as c,C as d,D as e,ae as f,R as g,q as h,m as i,g as j,E as k,Y as l,st as m,at as n,H as o,h as p,f as q,Oe as r,w as s,G as t,A as u,me as v,k as w,s as x,p as y,_ as z,j as A,pt as B,Er as C,Ge as D,xe as E,wr as F,$c as G,Ar as H,Pt as I,Sr as J,Nc as K,_c as L,Ic as M,Rt as N,_r as O};
