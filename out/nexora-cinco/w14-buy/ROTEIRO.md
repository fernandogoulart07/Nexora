# NEXORA · Find · Check · Buy (14,5 s, 16:9, sem voz)

Pedido do dono (19/12/2026): curta cinematográfico de 10–15 s mostrando o fluxo de trabalho: procurar a carteira,
analisar o token e ir direto para o Altcoinist comprar, com um telefone na tela; música envolvente, efeitos sonoros,
cortes e muita animação no estilo After Effects.

Dados **simulados** (carteira 0x7a3c…91f2, TOKEN B, CA 0x9f3c…e21a): o selo "ILLUSTRATIVE SIMULATION · SIMULATED DATA"
fica no canto de 1,2 a 11,9 s e o fim diz "NOT FINANCIAL ADVICE". O método da nota não aparece (Fase V).

| Tempo | Cena | Som (efeitos do site) |
|---|---|---|
| 0–1,0 | logo NEXORA com glitch e faixa anamórfica, "FIND · CHECK · BUY", zoom atravessando | pulse; swoosh no zoom |
| 1,0–3,5 | 01 · galáxia de carteiras, busca "top wallets · robinhood chain", radar, a mira trava na #1 (score 88,4), chips, clique e crash zoom | wallet na trava; swoosh no zoom |
| 3,5–4,5 | ficha da carteira: anel da nota contando, posições, TOKEN B em destaque, clique; chicote (whip) | swoosh no chicote |
| 4,5–8,0 | 02 · CHECK THE TOKEN: gráfico, números contando, 6 checagens (liquidez, volume, honeypot, taxa, vendedores reais, dev nunca vendeu), carimbo PASSED THE FILTER, botão BUY ON ALTCOINIST, clique, "CA COPIED", crash zoom no botão | rise (pico no drop), wallet no carimbo, token na cópia, swoosh no zoom |
| 8,0–12,0 | 03 · BUY ON ALTCOINIST: o telefone entra em 3D, cola o CA, cartão do bot, teclado, toque em "Buy 0.05 ETH", "Buying…", "Buy confirmed", BOUGHT ✓ com onda de partículas; chicote | pulse no drop, token no toque, chime no "Buy confirmed", swoosh no chicote |
| 12,0–14,5 | NEXORA × Altcoinist, FIND. CHECK. BUY. nas batidas, @nexora_Pons, aviso | swell |

Pós (no `film.html`): tremida de câmera nos impactos, aberração cromática, flashes, desfoque de zoom e de chicote, glitch,
vazamentos de luz, vinheta, granulado.

Trilha original (`music.py`): 120 BPM, Lá menor (Am · F · C · G) → Dó maior no fim; intro com arpejo subindo, groove com
bumbo 4/4 e riff de pluck, uma nota subindo em cada ✓, rufo no carimbo, silêncio de 0,25 s, drop no telefone (acordes com
pump, palmas, tema do lead), sinos no FIND. CHECK. BUY. Efeitos **só os do site**, no volume relativo real à música
(`../f5-filter/sfx/audio/sfx/*.f32`). O `metal` do site sumia debaixo da música (−10 a −12 dB): na trava da carteira entrou
o `wallet` e no toque do telefone o `token`. Mix: −14,1 LUFS, pico verdadeiro −1,8 dBTP.

## Refazer
```
cd out/nexora-cinco && python3 -m http.server 8161 &      # servidor dos quadros
python3 w14-buy/timeline.py                              # tl.json
python3 w14-buy/music.py                                 # audio/mix.wav (precisa dos efeitos em ../f5-filter/sfx/audio/sfx)
w14-buy/render.sh                                        # NEXORA-Find-Check-Buy-14s.mp4 (~1 min)
python3 common/verify.py w14-buy 0.5,2.2,3.8,5.9,7.4,8.9,10.3,10.9,12.6,13.8
```
Prévia de quadros: `node common/render.js w14-buy preview 3.75,7.3` → `prev/`.
