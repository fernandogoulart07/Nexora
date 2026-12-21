// Resultados REAIS das análises feitas pela fila em 21/12/2026 (logs do e2e no Robinhood Chain), como /api/scan?id= devolve.
// A ordem da fila no vídeo é montada para a demonstração; os números de cada resultado são os da análise de verdade.
module.exports = {
  HRGL: {id: 'hrgl', kind: 'token', address: '0x4e25fc4ca42f79d59c5076d5c944ef69a111f086', symbol: 'HRGL', realSec: 554, result: {
    kind: 'token', symbol: 'HRGL', name: 'Hourglass', verdict: 'REJECTED', passed: false, reasons: ['DEV_SIDE_WALLET_SOLD', 'NO_BUYS_LAST_60_MIN'],
    checks: {market: ['NO_BUYS_LAST_60_MIN'], contract: [], trades: [], dev: [], deep: ['DEV_SIDE_WALLET_SOLD']},
    market: {fdv: 13525, liquidity: 9267.78, volume24h: 14635.51, volume6h: 6893.02, buys1h: 0, sells1h: 2, drawdownPct: 59.7, createdAt: 1797614994},
    contract: {holders: 118, tax: [0, 0]}, dev: {address: '0xf35960e72d6f4e457702540b63ebab5c81191702', status: 'CLEAN', burns: 1, launchBlock: 141297706},
    deep: {status: 'SOLD', linked: 7, holdPct: 3.419, soldVia: ['eth', 'token'], hours: [3, 1]}, sellers24h: 85, traders24h: 124},
    liveData: {meta: {symbol: 'HRGL', name: 'Hourglass'},
      market: {fdv: 13525, liquidity: 9267.78, volume24h: 14635.51, buys1h: 0, sells1h: 2, drawdownPct: 59.7, createdAt: 1797614994, flags: ['NO_BUYS_LAST_60_MIN']},
      contract: {holders: 118, tax: [0, 0]}, trades: {sellers24h: 85, traders24h: 124},
      dev: {address: '0xf35960e72d6f4e457702540b63ebab5c81191702', launchBlock: 141297706, status: 'CLEAN', burns: 1, group: null},
      deep: {status: 'SOLD', linked: 7, holdPct: 3.419, soldVia: ['eth', 'token'], hours: [3, 1]}}},
  OVRD: {id: 'ovrd', kind: 'token', address: '0x0f49c62d6b594323f7e61a8578c48d41b5e889e2', symbol: 'OVRD', realSec: 269, result: {
    kind: 'token', symbol: 'OVRD', name: 'Overdrive', verdict: 'QUARANTINE', passed: true, reasons: [],
    checks: {market: [], contract: [], trades: [], dev: [], deep: []},
    market: {fdv: 27738, liquidity: 14748.17, volume24h: 42067.37, volume6h: 8582.14, buys1h: 21, sells1h: 12, drawdownPct: 43.6, createdAt: 1797622180, dex: 'uniswap'},
    contract: {holders: 250, tax: [0, 0]}, dev: {address: '0x700bb54608d54944a6e4b23804ad423e630119c8', status: 'CLEAN', burns: 2, cluster: 1, launchBlock: 141366069},
    deep: {status: 'CLEAN', linked: 0, holdPct: 0.572, soldVia: [], soldTx: [], reused: false, hours: [3, 1]}, sellers24h: 78, traders24h: 142},
    // o que o painel MANDY AO VIVO recebe enquanto roda (job.live), com os mesmos números reais, etapa por etapa
    liveData: {meta: {symbol: 'OVRD', name: 'Overdrive'},
      market: {fdv: 27738, liquidity: 14748.17, volume24h: 42067.37, buys1h: 21, sells1h: 12, drawdownPct: 43.6, createdAt: 1797622180, dex: 'uniswap'},
      contract: {holders: 250, tax: [0, 0]}, trades: {sellers24h: 78, traders24h: 142},
      dev: {address: '0x700bb54608d54944a6e4b23804ad423e630119c8', launchBlock: 141366069, status: 'CLEAN', burns: 2, group: 1},
      deep: {status: 'CLEAN', linked: 0, holdPct: 0.572, reused: false, hours: [3, 1]}}},
  OFFN: {id: 'offn', kind: 'token', address: '0x76b63a1b15c25a5efe3700a14c11318bc198c372', symbol: 'OFFICENOUN', realSec: 19, result: {
    kind: 'token', symbol: 'OFFICENOUN', name: 'Office Noun', verdict: 'REJECTED', passed: false, reasons: ['DEV_CONTROLS_LIQUIDITY'],
    checks: {market: [], contract: [], trades: [], dev: ['DEV_CONTROLS_LIQUIDITY'], deep: null},
    market: {fdv: 25282, liquidity: 16936.14, volume24h: 60777.65, volume6h: 60777.65, buys1h: 175, sells1h: 120, drawdownPct: null, createdAt: 1797832764},
    contract: {holders: null, tax: [0, 0]}, dev: {address: '0x873d4842102dfd3964a2e06de4c8e6bec49298ed', status: 'CLEAN', burns: 0, launchBlock: 143127871},
    deep: null, sellers24h: 74, traders24h: 114}},
  WAL: {id: 'w022c', kind: 'wallet', address: '0x022c2f7a218fa3f114cd15d3e62175cfbf2de3ff', realSec: 536, result: {
    kind: 'wallet', verdict: 'QUARANTINE', status: 'WATCHLIST', reasons: [], score: 82.3,
    stats: {closed: 14, wins: 11, winRate: 0.786, x2: 3, realizedPnlUsd: 7022.22, openValueUsd: 208.17, tokens: 22, trades24h: 11, trades7d: 11},
    coverage: {days: 30, fullDays: 30, complete: true, txs: 87}, candidate: true, onMap: 0,
    // posições reais da carteira (ordenadas pelo resultado realizado)
    positions: [
      {sym: 'XSTR', buyUsd: 328.83, sellUsd: 5170.84, realizedUsd: 4842, multiple: 15.725, closed: true},
      {sym: 'CLAWDE', buyUsd: 513.11, sellUsd: 1420.05, realizedUsd: 932.59, multiple: 2.768, closed: true},
      {sym: 'SPARE', buyUsd: 356.85, sellUsd: 663.96, realizedUsd: 307.11, multiple: 1.861, closed: true},
      {sym: 'QEPE', buyUsd: 819.16, sellUsd: 847.48, realizedUsd: 156.95, multiple: null, closed: false},
      {sym: 'Inu', buyUsd: 332.91, sellUsd: 471.76, realizedUsd: 138.85, multiple: 1.417, closed: true},
      {sym: 'ALM', buyUsd: 559.07, sellUsd: 656.31, realizedUsd: 97.24, multiple: 1.174, closed: true},
      {sym: 'MOONCAT', buyUsd: 287.66, sellUsd: 216.84, realizedUsd: 16.08, multiple: null, closed: false},
      {sym: 'PROBEBOT', buyUsd: 239.55, sellUsd: 56.79, realizedUsd: -3.09, multiple: null, closed: false},
      {sym: 'OFFICENOUN', buyUsd: 349.78, sellUsd: 319.14, realizedUsd: -30.64, multiple: 0.912, closed: true},
      {sym: 'ORLA', buyUsd: 661.23, sellUsd: 625.68, realizedUsd: -35.55, multiple: 0.946, closed: true},
    ]}},
};
