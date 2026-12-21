// Linha do tempo do vídeo TOP 5 DO RADAR (animação própria, sem gravar o site).
// Mesma grade do vídeo do MAPA DO DEV: TECHNO do rádio da NEXORA a 128 BPM; batida k = k·B s (o mix.py corta os 0,05 s
// antes da 1ª nota da estação). Cenas, efeitos do site, falas gravadas da Mandy, flashes e a edição da música saem daqui.
// Dados (21/12/2026): os 5 tokens da lista do radar no site às 16:56 UTC, na ordem de lá. Cotação da DEX Screener às 16:59 UTC
// (valor de mercado, liquidez, volume 24 h); holders e vendedores reais do scan do servidor às 14:35 UTC (radar/top10.json);
// o que o dev fez: data/nexora_dev_maps.json e data/nexora_token_radar.json (análise profunda); carteiras e notas:
// data/nexora_wallet_scores.json com o corte do mapa (scripts/wallets_v3.kept_wallets), as mesmas posições #N do site.
(function (root) {
  'use strict';
  const BPM = 128, B = 60 / BPM, FPS = 60, TAIL = 1.25;

  // falas já gravadas no site (EN Brittney bt1, PT Jessica js3); on/off = começo e fim da voz dentro do arquivo
  const VOICE = {"pt": {"wallets": {"t": "Aqui estão as carteiras inteligentes, ordenadas pelo Nexora Score.", "f": "assets/vo/pt/c61e8ab6.js3.mp3", "d": 4.08, "on": 0.08, "off": 3.77}, "clean2": {"t": "Limpo: esse dev nunca vendeu nenhum token.", "f": "assets/vo/pt/e19e16ab.js3.mp3", "d": 2.712, "on": 0.06, "off": 2.51}, "clean": {"t": "O dev nunca vendeu. Nem um centavo.", "f": "assets/vo/pt/763cd80f.js3.mp3", "d": 2.424, "on": 0.1, "off": 2.08}, "burnall": {"t": "Ele queimou tudo o que tinha.", "f": "assets/vo/pt/dd14fb88.js3.mp3", "d": 1.92, "on": 0.1, "off": 1.55}, "nobuy": {"t": "Ele lançou sem comprar nada.", "f": "assets/vo/pt/e61aef06.js3.mp3", "d": 1.968, "on": 0.09, "off": 1.51}, "lock": {"t": "Ele travou tokens num contrato. Isso não é venda.", "f": "assets/vo/pt/2d7f2c77.js3.mp3", "d": 3.336, "on": 0.1, "off": 2.85}, "buy": {"t": "E ele continuou comprando depois do lançamento.", "f": "assets/vo/pt/aa756212.js3.mp3", "d": 3.0, "on": 0.1, "off": 2.63}, "list": {"t": "Só dev limpo entra na lista da NEXORA.", "f": "assets/vo/pt/e09fb74f.js3.mp3", "d": 2.664, "on": 0.09, "off": 2.23}}, "en": {"wallets": {"t": "Here are the smart wallets, ranked by Nexora Score.", "f": "assets/vo/en/fdb33894.bt1.mp3", "d": 3.483, "on": 0.1, "off": 3.22}, "clean2": {"t": "Clean: this dev never sold a single token.", "f": "assets/vo/en/a2739a13.bt1.mp3", "d": 2.554, "on": 0.14, "off": 2.23}, "clean": {"t": "The dev never sold. Not one cent.", "f": "assets/vo/en/d54c0ecc.bt1.mp3", "d": 2.09, "on": 0.09, "off": 2.02}, "burnall": {"t": "He burned everything he kept.", "f": "assets/vo/en/9e722b90.bt1.mp3", "d": 1.44, "on": 0.11, "off": 1.15}, "nobuy": {"t": "He launched without buying any.", "f": "assets/vo/en/7d186384.bt1.mp3", "d": 1.718, "on": 0.09, "off": 1.34}, "lock": {"t": "He locked tokens in a contract. That's not a sale.", "f": "assets/vo/en/70ee0c74.bt1.mp3", "d": 3.39, "on": 0.11, "off": 3.05}, "buy": {"t": "And he kept buying after the launch.", "f": "assets/vo/en/01caa17f.bt1.mp3", "d": 1.95, "on": 0.04, "off": 1.64}, "list": {"t": "Only clean devs make the NEXORA list.", "f": "assets/vo/en/23b540f6.bt1.mp3", "d": 2.229, "on": 0.04, "off": 1.92}}};

  // as 30 carteiras do mapa que negociaram os 5 tokens: [posição no mapa, NEXORA Score, índices dos tokens]
  const WAL = [[11, 77.7, [4]], [21, 73.5, [0, 1]], [39, 69.5, [2]], [40, 69.2, [4]], [42, 69.0, [0]], [47, 68.4, [0]], [52, 67.4, [0, 4]], [57, 67.2, [0]], [59, 66.9, [4]], [60, 66.7, [2]], [68, 65.7, [1]], [75, 65.0, [2, 3]], [78, 64.6, [4]], [79, 64.6, [4]], [84, 64.2, [0]], [87, 64.0, [0, 1]], [90, 63.4, [0]], [97, 62.2, [2, 0, 4]], [98, 62.1, [4]], [100, 62.0, [4]], [103, 61.6, [3]], [110, 61.1, [3]], [112, 60.7, [4]], [113, 60.6, [4]], [123, 58.8, [3]], [124, 58.3, [4]], [127, 57.9, [0]], [129, 57.6, [4]], [130, 57.6, [2]], [132, 57.2, [1]]];

  // os 5 tokens, na ordem do radar do site (16:56 UTC). w = carteiras do mapa nele [posição, nota], da maior nota para a menor
  const TOKS = [
    {sym: 'NODR', ca: '0x3ecdef9c4f54064dcad8efe55c5f06ac6130fa4a', pal: 'blue', lp: 1, born: '19/12', mc: 12668, liq: 8833, vol: 22387, hold: 108, sell: 83, voice: 'clean2',
      w: [[21, 73.5], [42, 69.0], [47, 68.4], [52, 67.4], [57, 67.2], [84, 64.2], [87, 64.0], [90, 63.4], [97, 62.2], [127, 57.9]]},
    {sym: 'ACRD', ca: '0x11a467d7e1a7d101ad25e42ca92239dc1878d01a', pal: 'side', lp: 1, born: '18/12', mc: 9803, liq: 7578, vol: 11800, hold: 106, sell: 80, voice: 'burnall',
      w: [[21, 73.5], [68, 65.7], [87, 64.0], [132, 57.2]]},
    {sym: 'RUNNER', ca: '0xecb1182fd882fee3eb3d5aba10d5f8c639cf1337', pal: 'buy', lp: 0, born: '18/12', mc: 44803, liq: 19300, vol: 18057, hold: 158, sell: 40, voice: 'nobuy',
      w: [[39, 69.5], [60, 66.7], [75, 65.0], [97, 62.2], [130, 57.6]]},
    {sym: 'WANK', ca: '0x1a400f1c40e334b284336d968dd32d2398d2b2bc', pal: 'contract', lp: 1, born: '19/12', mc: 84884, liq: 28605, vol: 12394, hold: 672, sell: 25, voice: 'lock',
      w: [[75, 65.0], [103, 61.6], [110, 61.1], [123, 58.8]]},
    {sym: 'CUBS', ca: '0xf2883cc7f288d249eb8d707592bf262bc823b67c', pal: 'gold', lp: 1, born: '17/12', mc: 41918, liq: 18122, vol: 57074, hold: 274, sell: 97, voice: 'buy',
      w: [[11, 77.7], [40, 69.2], [52, 67.4], [59, 66.9], [78, 64.6], [79, 64.6], [97, 62.2], [98, 62.1], [100, 62.0], [112, 60.7], [113, 60.6], [124, 58.3], [129, 57.6]]}
  ];

  // o que cada token tem de positivo (o que o filtro e a análise do dev leram); 'i' = informação neutra, mostrada sem esconder
  const TX = {
    pt: {
      usd: v => 'US$ ' + (v / 1000).toFixed(1).replace('.', ',') + ' mil', sc: v => v.toFixed(1).replace('.', ','), int: v => v.toLocaleString('pt-BR'),
      hudL: 'NEXORA // TOP 5 DO RADAR', hudR: 'ROBINHOOD CHAIN · 4663',
      scan: 'SCAN://radar  ·  filtro: mercado, contrato, dev, carteiras laterais',
      h398: 'TOKENS ANALISADOS', hFilter: 'FILTRO DA NEXORA', hLeft1: 'SOBRARAM', hLeft2: '5.',
      titleA: 'TOP 5 DO RADAR', titleB: 'CARTEIRAS COM NOTA ALTA · DEV LIMPO · SEM RED FLAG', titleC: 'TUDO LIDO NA BLOCKCHAIN · 21/12/2026',
      wTitle: 'AS CARTEIRAS POR TRÁS DELES', wFunnel: [['1.122', 'CARTEIRAS ANALISADAS'], ['135', 'NO MAPA DA NEXORA'], ['30', 'NESSES 5 TOKENS']],
      wSub: 'NEXORA SCORE DE CADA CARTEIRA · 30 DIAS DE OPERAÇÕES ON-CHAIN',
      topW: ['CARTEIRA #11 DO MAPA', 'NEXORA SCORE', '77,7', '13 DE 14 POSIÇÕES NO LUCRO', 'REALIZOU 7,9× NO $CUBS'],
      radar: 'RADAR', of5: 'DE 5', mcL: 'VALOR DE MERCADO', liqL: 'LIQUIDEZ', volL: 'VOLUME 24H', holdL: 'HOLDERS',
      walL: n => n + ' CARTEIRAS DO MAPA', best: 'MELHOR NOTA', more: n => '+' + n, rank: '#',
      stamp: 'SEM RED FLAG', stampSub: 'PASSOU EM TUDO NO FILTRO DA NEXORA',
      checks: [
        [['ok', 'DEV NUNCA VENDEU'], ['ok', 'DEV QUEIMOU 1,15% · SEGURA 0%'], ['ok', 'CARTEIRA LATERAL NÃO VENDEU'], ['ok', 'CONTRATO CHECADO · TAXA 0%']],
        [['ok', 'DEV NUNCA VENDEU'], ['ok', 'QUEIMOU TUDO EM MENOS DE 3 MIN'], ['ok', 'DEV SEGURA 0% DA OFERTA'], ['ok', 'CONTRATO CHECADO · TAXA 0%']],
        [['ok', 'DEV NUNCA VENDEU'], ['ok', 'LANÇOU SEM COMPRAR · 0 ETH'], ['ok', 'NENHUMA CARTEIRA LATERAL'], ['ok', 'CONTRATO CHECADO · TAXA 0%']],
        [['ok', 'DEV NUNCA VENDEU'], ['ok', 'TRAVOU 5% NUM CONTRATO'], ['ok', 'CONTRATO CHECADO · TAXA 0%'], ['i', 'DEV AINDA SEGURA 20% · NUNCA VENDEU']],
        [['ok', 'DEV NUNCA VENDEU'], ['ok', 'RECOMPROU E QUEIMOU · 3 QUEIMAS'], ['ok', 'CARTEIRAS DO MAPA: ATÉ 10,2×'], ['ok', 'CONTRATO CHECADO · TAXA 0%']]
      ],
      tags: ['83 VENDEDORES REAIS EM 24H', 'MENOR VALOR DE MERCADO DOS 5', 'DEV COM 0% DA OFERTA', '672 HOLDERS · O MAIOR DOS 5', 'MAIS CARTEIRAS DO MAPA DOS 5'],
      born: d => 'LANÇADO ' + d,
      recapT: 'OS 5 DO RADAR AGORA', recapS: 'TODOS: DEV NUNCA VENDEU · CONTRATO CHECADO · SEM RED FLAG NO FILTRO',
      rc: ['DEV NUNCA VENDEU', 'CONTRATO CHECADO', 'SEM RED FLAG'], listTitle1: 'SÓ DEV LIMPO ', listTitle2: 'ENTRA NO RADAR',
      end1: 'TOP 5 DO RADAR', end2: 'Ao vivo no site da NEXORA.', endUrl: 'nexorapons.app',
      endFt: ['DADOS ON-CHAIN · 21/12/2026 17:00 UTC · A LISTA MUDA AO VIVO', 'NÃO É RECOMENDAÇÃO DE COMPRA']
    },
    en: {
      usd: v => '$' + (v / 1000).toFixed(1) + 'K', sc: v => v.toFixed(1), int: v => v.toLocaleString('en-US'),
      hudL: 'NEXORA // RADAR TOP 5', hudR: 'ROBINHOOD CHAIN · 4663',
      scan: 'SCAN://radar  ·  filter: market, contract, dev, side wallets',
      h398: 'TOKENS ANALYZED', hFilter: 'NEXORA FILTER', hLeft1: 'ONLY', hLeft2: '5 LEFT.',
      titleA: 'RADAR TOP 5', titleB: 'HIGH-SCORE WALLETS · CLEAN DEV · NO RED FLAGS', titleC: 'ALL READ ON-CHAIN · 12/21/2026',
      wTitle: 'THE WALLETS BEHIND THEM', wFunnel: [['1,122', 'WALLETS ANALYZED'], ['135', 'ON THE NEXORA MAP'], ['30', 'IN THESE 5 TOKENS']],
      wSub: 'NEXORA SCORE OF EACH WALLET · 30 DAYS OF ON-CHAIN TRADES',
      topW: ['MAP WALLET #11', 'NEXORA SCORE', '77.7', '13 OF 14 POSITIONS IN PROFIT', 'REALIZED 7.9× ON $CUBS'],
      radar: 'RADAR', of5: 'OF 5', mcL: 'MARKET CAP', liqL: 'LIQUIDITY', volL: '24H VOLUME', holdL: 'HOLDERS',
      walL: n => n + ' MAP WALLETS', best: 'TOP SCORE', more: n => '+' + n, rank: '#',
      stamp: 'NO RED FLAGS', stampSub: 'PASSED EVERY NEXORA FILTER CHECK',
      checks: [
        [['ok', 'DEV NEVER SOLD'], ['ok', 'DEV BURNED 1.15% · HOLDS 0%'], ['ok', 'SIDE WALLET DIDN’T SELL'], ['ok', 'CONTRACT CHECKED · 0% TAX']],
        [['ok', 'DEV NEVER SOLD'], ['ok', 'BURNED IT ALL IN UNDER 3 MIN'], ['ok', 'DEV HOLDS 0% OF SUPPLY'], ['ok', 'CONTRACT CHECKED · 0% TAX']],
        [['ok', 'DEV NEVER SOLD'], ['ok', 'LAUNCHED WITHOUT BUYING · 0 ETH'], ['ok', 'NO SIDE WALLETS'], ['ok', 'CONTRACT CHECKED · 0% TAX']],
        [['ok', 'DEV NEVER SOLD'], ['ok', 'LOCKED 5% IN A CONTRACT'], ['ok', 'CONTRACT CHECKED · 0% TAX'], ['i', 'DEV STILL HOLDS 20% · NEVER SOLD']],
        [['ok', 'DEV NEVER SOLD'], ['ok', 'BOUGHT BACK AND BURNED · 3 BURNS'], ['ok', 'MAP WALLETS: UP TO 10.2×'], ['ok', 'CONTRACT CHECKED · 0% TAX']]
      ],
      tags: ['83 REAL SELLERS IN 24H', 'LOWEST MARKET CAP OF THE 5', 'DEV HOLDS 0% OF SUPPLY', '672 HOLDERS · MOST OF THE 5', 'MOST MAP WALLETS OF THE 5'],
      born: d => 'LAUNCHED ' + d.split('/').reverse().join('/'),
      recapT: 'THE RADAR TOP 5 RIGHT NOW', recapS: 'ALL: DEV NEVER SOLD · CONTRACT CHECKED · NO RED FLAGS IN THE FILTER',
      rc: ['DEV NEVER SOLD', 'CONTRACT CHECKED', 'NO RED FLAGS'], listTitle1: 'ONLY CLEAN DEVS ', listTitle2: 'MAKE THE RADAR',
      end1: 'RADAR TOP 5', end2: 'Live on the NEXORA site.', endUrl: 'nexorapons.app',
      endFt: ['ON-CHAIN DATA · 12/21/2026 17:00 UTC · THE LIST CHANGES LIVE', 'NOT A BUY RECOMMENDATION']
    }
  };

  function build(lang) {
    const V = VOICE[lang], T = TX[lang];
    const S = [], E = [];
    let k = 0;
    const at = b => +(b * B).toFixed(6);
    const ev = o => E.push(o);
    const sfx = (b, n, dt = 0) => ev({k: 'sfx', t: +(at(b) + dt).toFixed(4), n});
    const say = (b, key, pose) => { const v = V[key]; ev({k: 'say', t: at(b), d: v.d, f: v.f, key, text: v.t, on: v.on, off: v.off, pose}); return b + v.d / B; };
    const flash = (b, a, c = '#ffffff') => ev({k: 'flash', t: at(b), a, c});
    const shake = (b, a) => ev({k: 'shake', t: at(b), a});
    const glitch = (b, d) => ev({k: 'glitch', t: at(b), d});
    const mb = (b0, b1, n) => ev({k: 'mb', t0: at(b0), t1: at(b1), n});
    const mus = o => ev(Object.assign({k: 'mus'}, o));
    function scene(id, beats, f, m) {
      const base = k, s = {id, k0: base, k1: base + beats, t0: at(base), t1: at(base + beats), m: m || {}};
      S.push(s); f && f(b => base + b, s); k += beats; return s;
    }

    // 1 · GANCHO: 398 tokens viram pontos; o filtro derruba quase todos; sobram 5
    scene('hook', 8, b => {
      sfx(b(0), 'blip');
      sfx(b(1), 'metal'); flash(b(1), .22); shake(b(1), 8); mb(b(1), b(1.3), 4);
      for (let x = 1.5; x < 3; x += .5) sfx(b(x), 'tick');
      sfx(b(3), 'err'); glitch(b(3), .18); flash(b(3), .3, '#ff4d5e'); shake(b(3), 12); mb(b(3), b(3.3), 4);
      sfx(b(4), 'swoosh');
      sfx(b(5), 'metal'); sfx(b(5), 'chime'); flash(b(5), .4, '#fff3cc'); shake(b(5), 18); mb(b(5), b(5.3), 4);
      sfx(b(8), 'rise', -2.35); sfx(b(8), 'rev', -.42); mb(b(7), b(8), 6);
      mus({type: 'lp', t0: at(b(0)), t1: at(b(7.5)), f0: 150, f1: 2600});
      mus({type: 'gap', t0: at(b(7.5)), t1: at(b(8))});
    });
    // 2 · TÍTULO (queda): os 5 em fila
    scene('title', 4, b => {
      sfx(b(0), 'pulse'); sfx(b(0), 'swell'); flash(b(0), .85); shake(b(0), 24); mb(b(0), b(0.35), 6);
      [.5, 1, 1.5, 2, 2.5].forEach(x => sfx(b(x), 'blip'));
      sfx(b(4), 'swoosh', -.3); mb(b(3.55), b(4), 6);
    });
    // 3 · AS CARTEIRAS: 1.122 → 135 → 30, a rede das 30 carteiras e a melhor nota
    scene('wallets', 16, b => {
      sfx(b(0), 'pulse'); flash(b(0), .4); shake(b(0), 12); mb(b(0), b(.3), 4);
      say(b(1), 'wallets', 12);
      sfx(b(1), 'tick'); sfx(b(2), 'tick'); sfx(b(3), 'wallet');
      for (let x = 3.5; x < 7; x += .5) sfx(b(x), 'blip');
      sfx(b(7), 'token');
      sfx(b(10), 'pulse'); sfx(b(10), 'chime'); flash(b(10), .35, '#fff3cc'); shake(b(10), 12); mb(b(10), b(10.3), 4);
      sfx(b(11), 'tick'); sfx(b(11.5), 'tick'); sfx(b(12), 'tick');
      sfx(b(16), 'rise', -2.35); sfx(b(16), 'swoosh', -.3); mb(b(15.5), b(16), 6);
      mus({type: 'hp', t0: at(b(12)), t1: at(b(15.75)), f0: 30, f1: 900});
      mus({type: 'gap', t0: at(b(15.75)), t1: at(b(16))});
    });
    // 4 a 8 · OS 5 TOKENS, um por vez, passando da esquerda para a direita
    TOKS.forEach((tk, i) => {
      scene('tok', 12, b => {
        sfx(b(0), 'pulse'); sfx(b(0), 'token'); flash(b(0), .5); shake(b(0), 16); mb(b(0), b(.35), 6);
        sfx(b(1), 'tick'); sfx(b(1.5), 'tick'); sfx(b(2), 'tick');
        [1, 1.5, 2, 2.5].forEach(x => sfx(b(x), 'blip', .12));
        say(b(2.5), tk.voice, [14, 12, 10, 10, 13][i]);
        [4, 5, 6, 7].forEach((x, j) => sfx(b(x), T.checks[i][j][0] === 'i' ? 'tick' : 'wallet'));
        sfx(b(9), 'pulse'); sfx(b(9), 'chime'); flash(b(9), .45, '#c8ffe4'); shake(b(9), 18); mb(b(9), b(9.3), 5);
        if (i < TOKS.length - 1) { sfx(b(12), 'swoosh', -.3); mb(b(11.45), b(12), 7); }
        else { sfx(b(12), 'rev', -.42); mb(b(11.5), b(12), 6); }
      }, {i});
    });
    // 9 · OS 5 JUNTOS, depois "só dev limpo entra"
    scene('recap', 12, b => {
      sfx(b(0), 'pulse'); flash(b(0), .45); shake(b(0), 12); mb(b(0), b(.3), 4);
      say(b(.75), 'clean', 14);
      [1, 1.5, 2, 2.5, 3].forEach(x => sfx(b(x), 'wallet'));
      sfx(b(6), 'pulse'); sfx(b(6), 'chime'); flash(b(6), .5, '#c8ffe4'); shake(b(6), 18); mb(b(6), b(6.3), 5);
      say(b(6.5), 'list', 17);
      sfx(b(12), 'rev', -.42); mb(b(11.6), b(12), 5);
      mus({type: 'gap', t0: at(b(11.75)), t1: at(b(12))});
    });
    // 10 · CARTÃO FINAL
    scene('end', 8, b => {
      sfx(b(0), 'pulse'); sfx(b(0), 'chime'); flash(b(0), .75); shake(b(0), 16); mb(b(0), b(.35), 5);
      mus({type: 'lp', t0: at(b(5)), t1: at(b(8)) + TAIL, f0: 16000, f1: 220});
      mus({type: 'fade', t0: at(b(6.5)), t1: at(b(8)) + TAIL});
    });
    const dur = +(at(k) + TAIL).toFixed(4);
    S[S.length - 1].t1 = dur;
    return {lang, bpm: BPM, beat: B, fps: FPS, dur, nFrames: Math.round(dur * FPS), scenes: S, E, T, TOKS, WAL};
  }

  const api = {build, BPM, B, FPS, VOICE, TX, TOKS, WAL};
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.NXTL = api;
})(this);
