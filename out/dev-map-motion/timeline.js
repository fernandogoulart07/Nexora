// Linha do tempo do vídeo MAPA DO DEV (animação própria, sem gravar o site).
// Grade: TECHNO do rádio da NEXORA no andamento original, 128 BPM; batida k = k·B s (a 1ª nota da estação cai em 0,05 s e
// o mix.py corta esses 0,05 s). Tudo o que acontece (cenas, efeitos do site, falas gravadas da Mandy, flashes, cortes e as
// edições de filtro/ganho na música) sai daqui: o anim.js desenha e o mix.py monta o som com os mesmos instantes.
// Números: lidos de data/nexora_dev_maps.json e data/nexora_dev_cases.json (blockchain da Robinhood, 21/12/2026).
(function (root) {
  'use strict';
  const BPM = 128, B = 60 / BPM, FPS = 60, TAIL = 1.25;

  // falas já gravadas no site (EN Brittney bt1, PT Jessica js3); on/off = começo e fim da voz dentro do arquivo
  const VOICE = {"pt": {"open": {"t": "Novidade na NEXORA: o mapa da carteira do dev.", "f": "assets/vo/pt/91a2e335.js3.mp3", "d": 3.312, "on": 0.13, "off": 2.87}, "clean": {"t": "O dev nunca vendeu. Nem um centavo.", "f": "assets/vo/pt/763cd80f.js3.mp3", "d": 2.424, "on": 0.09, "off": 2.07}, "sold": {"t": "Alerta: o dev vendeu.", "f": "assets/vo/pt/dfce6d01.js3.mp3", "d": 1.584, "on": 0.08, "off": 1.34}, "side": {"t": "O dev vendeu por uma carteira lateral. Tá fora.", "f": "assets/vo/pt/0a1a76e1.js3.mp3", "d": 2.952, "on": 0.12, "off": 2.5}, "spread": {"t": "Ele espalhou tokens em outras carteiras, e elas venderam.", "f": "assets/vo/pt/c5e11f1a.js3.mp3", "d": 3.696, "on": 0.07, "off": 3.27}, "list": {"t": "Só dev limpo entra na lista da NEXORA.", "f": "assets/vo/pt/e09fb74f.js3.mp3", "d": 2.664, "on": 0.08, "off": 2.21}}, "en": {"open": {"t": "New on NEXORA: the dev wallet map.", "f": "assets/vo/en/de3c2bec.bt1.mp3", "d": 2.472, "on": 0.02, "off": 2.21}, "clean": {"t": "The dev never sold. Not one cent.", "f": "assets/vo/en/d54c0ecc.bt1.mp3", "d": 2.16, "on": 0.09, "off": 2.01}, "sold": {"t": "Red flag: the dev sold.", "f": "assets/vo/en/c2b78348.bt1.mp3", "d": 1.824, "on": 0.05, "off": 1.36}, "side": {"t": "The dev sold through a side wallet. Out.", "f": "assets/vo/en/d7793761.bt1.mp3", "d": 2.76, "on": 0.09, "off": 2.64}, "spread": {"t": "He spread tokens to other wallets, and they sold.", "f": "assets/vo/en/68fbb173.bt1.mp3", "d": 2.76, "on": 0.09, "off": 2.38}, "list": {"t": "Only clean devs make the NEXORA list.", "f": "assets/vo/en/23b540f6.bt1.mp3", "d": 2.28, "on": 0.03, "off": 1.91}}};

  const TX = {
    pt: {
      hook1: 'ANTES DE COMPRAR,', hook2: 'OLHE O DEV.', hook3: 'ELE VENDEU?',
      titleA: 'CARTEIRA DO DEV', titleB: 'MAPA DE BOLHAS · NEXORA', titleC: 'TUDO LIDO NA BLOCKCHAIN',
      dev: 'DEV', launch: 'LANÇAMENTO', buys: 'COMPRAS', burn: 'QUEIMA', sells: 'VENDAS', newW: 'CARTEIRA NOVA',
      funder: 'JÁ LANÇOU 5 TOKENS', w29: '29 CARTEIRAS', dex: 'VENDA NA DEX',
      ovrdCap: ['CADA', 'MOVIMENTO', 'DE QUEM', 'LANÇOU', 'O TOKEN'], ovrdKey: [1, 3],
      checking: 'CHECANDO VENDAS…', checked: 'VENDAS CHECADAS',
      cleanStamp: 'DEV NUNCA VENDEU', chips: ['LANÇOU COM 4,31%', 'COMPROU MAIS 13×', 'QUEIMOU 5%'],
      turn1: 'MAS NEM TODO DEV', turn2: 'É LIMPO.', turn3: '3 CASOS REAIS · REPROVADOS',
      caseL: 'CASO',
      nyseCap: ['VENDEU', 'TUDO', 'EM', '40', 'SEGUNDOS'], nyseKey: [1, 3, 4], soldStamp: 'O DEV VENDEU',
      hrglCap1: 'O DEV NÃO VENDEU.', hrglCap2: ['A', 'CARTEIRA', 'QUE', 'ELE', 'ABASTECEU,', 'SIM.'], hrglKey: [1, 4, 5],
      sideStamp: 'CARTEIRA LATERAL VENDEU',
      mikeCap1: ['37,7%', 'DA', 'OFERTA', 'EM', '29', 'CARTEIRAS'], mikeKey1: [0, 4],
      mikeCap2: ['AS', '29', 'VENDERAM', 'NO', 'MESMO', 'SEGUNDO'], mikeKey2: [1, 2, 4, 5], rejStamp: 'REPROVADO',
      listTitle: 'SÓ DEV LIMPO ENTRA NO RADAR', listL: 'REPROVADOS', listR: 'NO RADAR', gate: 'FILTRO · DEV + CARTEIRAS LATERAIS',
      end1: 'CARTEIRA DO DEV', end2: 'Em cada token do radar da NEXORA.', endFt: 'DADOS ON-CHAIN · ROBINHOOD CHAIN · NÃO É RECOMENDAÇÃO',
      tlTitle: 'LINHA DO TEMPO', now: 'AGORA', min: 'MIN',
      hudL: 'NEXORA // CARTEIRA DO DEV', hudR: 'ROBINHOOD CHAIN · 4663',
      ovrdTL: [['T+0', 'LANÇOU · 4,31%', 'gold'], ['T+1:04', 'QUEIMOU 4%', 'burn'], ['T+8:50', 'COMPRAS · 13×', 'buy'], ['T+71:03', 'QUEIMOU 1%', 'burn']],
      ovrdTL2: ['VENDAS', '0', 'ok'],
      nyseTL: [['T+0', 'LANÇOU · 15,08%', 'gold'], ['T+0:14', 'VENDEU 7,54%', 'sell'], ['T+0:40', 'VENDEU 7,54%', 'sell']],
      hrglTL: [['T−76 MIN', 'ETH › 3 CARTEIRAS NOVAS', 'eth'], ['T+0', 'LANÇOU · 1,34%', 'gold'], ['T+19:32', 'LATERAL VENDEU 1,19%', 'sell'], ['T+34:05', 'DEV QUEIMOU 1,34%', 'burn']],
      mikeTL: [['T−2:48', 'RECEBEU 29,39 ETH', 'serial'], ['T+0', 'LANÇOU · 66,14%', 'gold'], ['T+2:44', 'DEV VENDEU 2×', 'sell'], ['T+4:33', '1,3% › 29 CARTEIRAS', 'side'], ['T+20:13', 'AS 29 VENDERAM', 'sell']],
      launchSub: ['0,0766 ETH', '0,3005 ETH', '0,0235 ETH', '3,3005 ETH'],
      pct: {ovrdL: '+4,31%', buys: '13×', burn: '−5%', nyseL: '+15,08%', s1: '−7,54%', hrglL: '+1,34%', e1: '0,048 ETH', e2: '0,048 ETH', e3: '0,041 ETH', side: '−1,19%', mikeL: '+66,14%', eth: '29,39 ETH', w: '1,3%'},
      t1: 'T+0:14', t2: 'T+0:40', tm76: 'T−76 MIN', t0: 'T+0', t19: 'T+19:32', tm3: 'T−2:48', t2013: 'T+20:13'
    },
    en: {
      hook1: 'BEFORE YOU BUY,', hook2: 'CHECK THE DEV.', hook3: 'DID THE DEV SELL?',
      titleA: 'DEV WALLET MAP', titleB: 'BUBBLE MAP · NEXORA', titleC: 'ALL READ ON-CHAIN',
      dev: 'DEV', launch: 'LAUNCH', buys: 'BUYS', burn: 'BURN', sells: 'SALES', newW: 'NEW WALLET',
      funder: 'LAUNCHED 5 TOKENS', w29: '29 WALLETS', dex: 'SOLD ON DEX',
      ovrdCap: ['EVERY', 'MOVE', 'BY', 'THE WALLET THAT', 'LAUNCHED IT'], ovrdKey: [1, 4],
      checking: 'CHECKING SALES…', checked: 'SALES CHECKED',
      cleanStamp: 'DEV NEVER SOLD', chips: ['LAUNCHED WITH 4.31%', 'BOUGHT 13 MORE TIMES', 'BURNED 5%'],
      turn1: 'BUT NOT EVERY DEV', turn2: 'IS CLEAN.', turn3: '3 REAL CASES · REJECTED',
      caseL: 'CASE',
      nyseCap: ['SOLD', 'IT ALL', 'IN', '40', 'SECONDS'], nyseKey: [1, 3, 4], soldStamp: 'THE DEV SOLD',
      hrglCap1: 'THE DEV DIDN’T SELL.', hrglCap2: ['THE', 'WALLET', 'HE', 'FUNDED', 'DID.'], hrglKey: [1, 3, 4],
      sideStamp: 'SIDE WALLET SOLD',
      mikeCap1: ['37.7%', 'OF', 'SUPPLY', 'TO', '29', 'WALLETS'], mikeKey1: [0, 4],
      mikeCap2: ['ALL', '29', 'SOLD', 'IN', 'THE SAME', 'SECOND'], mikeKey2: [1, 2, 4, 5], rejStamp: 'REJECTED',
      listTitle: 'ONLY CLEAN DEVS MAKE THE RADAR', listL: 'REJECTED', listR: 'ON THE RADAR', gate: 'FILTER · DEV + SIDE WALLETS',
      end1: 'DEV WALLET MAP', end2: 'On every token in the NEXORA radar.', endFt: 'ON-CHAIN DATA · ROBINHOOD CHAIN · NOT A RECOMMENDATION',
      tlTitle: 'TIMELINE', now: 'NOW', min: 'MIN',
      hudL: 'NEXORA // DEV WALLET MAP', hudR: 'ROBINHOOD CHAIN · 4663',
      ovrdTL: [['T+0', 'LAUNCHED · 4.31%', 'gold'], ['T+1:04', 'BURNED 4%', 'burn'], ['T+8:50', 'BUYS · 13×', 'buy'], ['T+71:03', 'BURNED 1%', 'burn']],
      ovrdTL2: ['SALES', '0', 'ok'],
      nyseTL: [['T+0', 'LAUNCHED · 15.08%', 'gold'], ['T+0:14', 'SOLD 7.54%', 'sell'], ['T+0:40', 'SOLD 7.54%', 'sell']],
      hrglTL: [['T−76 MIN', 'ETH › 3 NEW WALLETS', 'eth'], ['T+0', 'LAUNCHED · 1.34%', 'gold'], ['T+19:32', 'SIDE WALLET SOLD 1.19%', 'sell'], ['T+34:05', 'DEV BURNED 1.34%', 'burn']],
      mikeTL: [['T−2:48', 'GOT 29.39 ETH', 'serial'], ['T+0', 'LAUNCHED · 66.14%', 'gold'], ['T+2:44', 'DEV SOLD 2×', 'sell'], ['T+4:33', '1.3% › 29 WALLETS', 'side'], ['T+20:13', 'ALL 29 SOLD', 'sell']],
      launchSub: ['0.0766 ETH', '0.3005 ETH', '0.0235 ETH', '3.3005 ETH'],
      pct: {ovrdL: '+4.31%', buys: '13×', burn: '−5%', nyseL: '+15.08%', s1: '−7.54%', hrglL: '+1.34%', e1: '0.048 ETH', e2: '0.048 ETH', e3: '0.041 ETH', side: '−1.19%', mikeL: '+66.14%', eth: '29.39 ETH', w: '1.3%'},
      t1: 'T+0:14', t2: 'T+0:40', tm76: 'T−76 MIN', t0: 'T+0', t19: 'T+19:32', tm3: 'T−2:48', t2013: 'T+20:13'
    }
  };

  // tokens reais (endereços) usados nos cabeçalhos
  const TOK = {
    OVRD: {t: '0x0f49c62d6b594323f7e61a8578c48d41b5e889e2', dev: '0x700bb54608d54944a6e4b23804ad423e630119c8'},
    NYSE: {t: '0x2e3af3c78dde94b51a703108eec05abb31064a52', dev: '0xcfb917f007c217b659baf4f3fae7e44b3607e865'},
    HRGL: {t: '0x4e25fc4ca42f79d59c5076d5c944ef69a111f086', dev: '0xf35960e72d6f4e457702540b63ebab5c81191702',
      side: ['0x5270be08c092f9388107ad8e6be86d3b982387d0', '0x1a37a28f33f16c84b85852979ebdc6c510f1a25b', '0xad6b74751c63c58eac67dde673b566935f700fc8']},
    MIKE: {t: '0x5fe4175522f4826cf873881c69b583a7ce32b863', dev: '0x75fc0a79e653a827cedd31c9cc389727780a07bb', funder: '0xb70ea3f47ce00106ba4656d53c853f89fb9ab287',
      lt: ['YODAO ×2', 'DROPEE', 'SCROLL', 'GCSA']}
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
    function scene(id, beats, f) {
      const base = k, s = {id, k0: base, k1: base + beats, t0: at(base), t1: at(base + beats), m: {}};
      S.push(s); f && f(b => base + b, s); k += beats; return s;
    }
    // momento (em batidas, a partir do início da fala) em que a voz diz a última palavra; arredondado à meia batida
    const lastWord = (key) => { const v = V[key], i = v.t.trimEnd().replace(/[.!?]$/, '').lastIndexOf(' ') + 1; return (v.on + (v.off - v.on) * i / v.t.length) / B; };

    // 1 · GANCHO (2 compassos, música abafada abrindo)
    scene('hook', 8, b => {
      sfx(b(0), 'blip');
      sfx(b(1), 'metal'); flash(b(1), .22); shake(b(1), 6); mb(b(1), b(1.3), 4);
      sfx(b(3), 'metal'); flash(b(3), .28); shake(b(3), 10); mb(b(3), b(3.3), 4);
      sfx(b(5), 'metal'); sfx(b(5), 'err'); glitch(b(5), .2); flash(b(5), .35); shake(b(5), 16); mb(b(5), b(5.3), 4);
      sfx(b(8), 'rise', -2.35); sfx(b(8), 'rev', -.42); mb(b(7), b(8), 6);
      mus({type: 'lp', t0: at(b(0)), t1: at(b(7.5)), f0: 150, f1: 2600});
      mus({type: 'gap', t0: at(b(7.5)), t1: at(b(8))});
    });
    // 2 · TÍTULO (queda)
    scene('title', 4, b => {
      sfx(b(0), 'pulse'); sfx(b(0), 'swell'); flash(b(0), .85); shake(b(0), 24); mb(b(0), b(0.35), 6);
      say(b(.5), 'open', 0);
      sfx(b(4), 'swoosh', -.3); mb(b(3.55), b(4), 6);
    });
    // 3 · MAPA DO $OVRD montando, depois a checagem das vendas
    scene('ovrd', 8, (b, s) => {
      s.m.pops = [0, 1, 2, 3];
      sfx(b(0), 'wallet'); sfx(b(1), 'wallet'); sfx(b(2), 'wallet'); sfx(b(3), 'tick');
      for (let x = 4; x < 8; x += .5) sfx(b(x), 'tick');
      sfx(b(8), 'rise', -2.35); sfx(b(8), 'rev', -.42);
      mus({type: 'hp', t0: at(b(4)), t1: at(b(7.75)), f0: 30, f1: 1100});
      mus({type: 'gap', t0: at(b(7.75)), t1: at(b(8))});
    });
    // 4 · VEREDITO LIMPO
    scene('clean', 8, b => {
      sfx(b(0), 'pulse'); sfx(b(0), 'chime'); flash(b(0), .6, '#c8ffe4'); shake(b(0), 18); mb(b(0), b(0.3), 5);
      say(b(.5), 'clean', 14);
      sfx(b(2), 'tick'); sfx(b(3), 'tick'); sfx(b(4), 'tick');
      sfx(b(8), 'rev', -.42); mb(b(7.6), b(8), 5);
    });
    // 5 · VIRADA
    scene('turn', 4, b => {
      sfx(b(0), 'err'); glitch(b(0), .22); flash(b(0), .5, '#ff4d5e'); shake(b(0), 14);
      sfx(b(2), 'metal'); glitch(b(2), .12); flash(b(2), .25, '#ff4d5e'); shake(b(2), 10); mb(b(2), b(2.3), 4);
      mus({type: 'lpHold', t0: at(b(0)), t1: at(b(3.75)), f: 650});
      mus({type: 'gap', t0: at(b(3.75)), t1: at(b(4))});
      sfx(b(4), 'rev', -.42);
    });
    // 6 · CASO 01 · $NYSE: o dev vendeu tudo em 40 s
    scene('nyse', 8, (b, s) => {
      s.m = {sell1: 1.5, sell2: 3, stamp: 4};
      sfx(b(0), 'pulse'); flash(b(0), .4); shake(b(0), 12); mb(b(0), b(.3), 4);
      sfx(b(1.5), 'metal'); flash(b(1.5), .18, '#ff4d5e'); shake(b(1.5), 6);
      sfx(b(3), 'metal'); flash(b(3), .18, '#ff4d5e'); shake(b(3), 6);
      sfx(b(4), 'pulse'); sfx(b(4), 'err'); flash(b(4), .5, '#ff4d5e'); shake(b(4), 20); glitch(b(4), .1); mb(b(4), b(4.3), 4);
      say(b(4.25), 'sold', 16);
      sfx(b(8), 'swoosh', -.32); mb(b(7.5), b(8), 6);
    });
    // 7 · CASO 02 · $HRGL: carteira lateral abastecida pelo dev vendeu
    scene('hrgl', 12, (b, s) => {
      s.m = {w: [.5, 1, 1.5], launch: 2.5, sell: 4, stamp: 5};
      sfx(b(0), 'wallet'); flash(b(0), .3); shake(b(0), 8); mb(b(0), b(.3), 4);
      [.5, 1, 1.5].forEach(x => sfx(b(x), 'blip'));
      sfx(b(2.5), 'wallet');
      sfx(b(4), 'metal'); flash(b(4), .25, '#ff4d5e'); shake(b(4), 8);
      sfx(b(5), 'pulse'); sfx(b(5), 'err'); flash(b(5), .5, '#ff4d5e'); shake(b(5), 20); glitch(b(5), .1); mb(b(5), b(5.3), 4);
      say(b(5.25), 'side', 3);
      sfx(b(12), 'rev', -.42); mb(b(11.6), b(12), 5);
    });
    // 8 · CASO 03 · $MIKE: dinheiro de quem já lançou 5 tokens; 29 carteiras venderam no mesmo segundo
    scene('mike', 12, (b, s) => {
      const v0 = 3.25, red = Math.round((v0 + lastWord('spread')) * 2) / 2, stamp = Math.min(red + 1, 11);
      s.m = {eth: 1, launch: 2, burst: 3, red, stamp};
      sfx(b(0), 'wallet'); sfx(b(0), 'token'); flash(b(0), .3); shake(b(0), 8); mb(b(0), b(.3), 4);
      sfx(b(1), 'blip'); sfx(b(2), 'wallet');
      sfx(b(3), 'swoosh'); sfx(b(3), 'token'); mb(b(3), b(3.6), 4);
      say(b(v0), 'spread', 10);
      sfx(b(red), 'pulse'); sfx(b(red), 'err'); flash(b(red), .55, '#ff4d5e'); shake(b(red), 22); glitch(b(red), .12); mb(b(red), b(red + .3), 4);
      sfx(b(stamp), 'metal'); flash(b(stamp), .25, '#ff4d5e'); shake(b(stamp), 10);
      sfx(b(12), 'rev', -.42); mb(b(11.6), b(12), 5);
    });
    // 9 · SÓ DEV LIMPO ENTRA NO RADAR
    scene('list', 8, (b, s) => {
      const chips = [['OVRD', 1], ['NYSE', 0], ['NODR', 1], ['HRGL', 0], ['TEVUKA', 1], ['MIKE', 0], ['OMEGA', 1], ['HARAMBE', 0], ['ACRD', 1], ['MOBYLAH', 1]];
      s.m = {chips: chips.map((c, i) => ({sym: c[0], ok: c[1], b: 1 + i * .5}))};
      sfx(b(0), 'pulse'); flash(b(0), .45); shake(b(0), 12); mb(b(0), b(.3), 4);
      say(b(.75), 'list', 5);
      s.m.chips.forEach(c => sfx(b(c.b + .5), c.ok ? 'blip' : 'metal'));
      sfx(b(8), 'rev', -.42); mb(b(7.6), b(8), 5);
    });
    // 10 · CARTÃO FINAL
    scene('end', 8, b => {
      sfx(b(0), 'pulse'); sfx(b(0), 'chime'); flash(b(0), .75); shake(b(0), 16); mb(b(0), b(.35), 5);
      mus({type: 'lp', t0: at(b(5)), t1: at(b(8)) + TAIL, f0: 16000, f1: 220});
      mus({type: 'fade', t0: at(b(6.5)), t1: at(b(8)) + TAIL});
    });
    const dur = +(at(k) + TAIL).toFixed(4);
    S[S.length - 1].t1 = dur;
    return {lang, bpm: BPM, beat: B, fps: FPS, dur, nFrames: Math.round(dur * FPS), scenes: S, E, T, TOK};
  }

  const api = {build, BPM, B, FPS, VOICE, TX, TOK};
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.NXTL = api;
})(this);
