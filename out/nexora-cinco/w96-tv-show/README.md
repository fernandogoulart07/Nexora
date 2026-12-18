# NEXORA LIVE · programa de TV synthwave com a Mandy (inglês), 18/12/2026

Pedido do dono: "um vídeo mostrando o site com a estética synthwave com um 3D em movimento e coisas acontecendo na tela com a
Mandy apresentando, algo como um programa de TV, onde ela encontra um token a partir das wallets, manda o sinal no Altcoinist e
no FOMO e depois mostra o token subindo muito".
Saída: `NEXORA-LIVE-TV-Show-16x9-EN.mp4` (1920×1080, 30 qps, 51,6 s, −14 LUFS).

**Prévia de conceito com dados simulados:** o token (`$DEMO`), as carteiras (W-07, W-23, W-41), as checagens, os sinais e o
gráfico são inventados, e a tela diz isso o tempo todo ("CONCEPT PREVIEW · SIMULATED DATA", "SIMULATED", "NOT FINANCIAL
ADVICE"). As telas do estúdio são capturas reais do site (`capturas.js`). Nada explica como a nota é calculada (Fase V).

## Roteiro

| Tempo | Bloco | Mandy | Fala (Brittney) |
|---|---|---|---|
| 0:00–0:06 | abertura: a TV liga, voo rasante sobre o chão quadriculado até o sol listrado, montanhas em arame; NEXORA cromado bate no swoosh, LIVE em neon, "THE SMART WALLET SHOW" | | |
| 0:06–0:14,4 | estúdio: telas flutuando com o site de verdade (TOP WALLETS, CABALS, NEXORA FM, terminal); nome "MANDY · HOST" | entra em holograma, acena | "Good evening, and welcome to NEXORA, live! I'm Mandy." / "Tonight, we're following the smart wallets." |
| 0:14,4–0:21,6 | SEGMENT 01 · WALLET SCAN: rede de carteiras em 3D, feixe de varredura, 3 carteiras acendem (sons `wallet`), o token nasce no meio (`token`) e as linhas douradas ligam as 3 | aponta | "Look at this! Three of my top wallets just bought the same brand-new token, minutes apart." |
| 0:21,6–0:28,8 | SEGMENT 02 · SAFETY CHECK: cartão do `$DEMO` girando em 3D, checagens (liquidez, contrato, honeypot, carteiras) e carimbo SIGNAL (`chime`) | | "Liquidity checks out, and the contract looks clean. That's a signal." |
| 0:28,8–0:34,2 | SEGMENT 03 · THE SIGNAL: o cartão vai para o lado, pacotes de luz voam para os cartões do Altcoinist (logo do site) e do FOMO (só o nome, ícone neutro), "SENT ✓" (`chime`) | mãos juntas | "Sending it to Altcoinist and FOMO... Done!" |
| 0:34,2–0:44,4 | SEGMENT 04 · AFTER THE SIGNAL: a música fecha e abre de uma vez (`rise` no pico), corrida sobre o chão, velas 3D subindo do chão, contador +1,140% / 12.4×, NEW HIGH e faíscas | | "And there it goes! Up over a thousand percent since the signal!" |
| 0:44,4–0:51,6 | encerramento: o gráfico afunda no chão, a câmera sobe para o sol, NEXORA LIVE, FOLLOW THE WALLETS, X · @nexora_Pons, aviso; a TV desliga (`rev`) | acena | "That's NEXORA. Follow the wallets. See you on chain!" |

- **HUD de TV:** marca NEXORA + LIVE piscando, aviso fixo de dados simulados, letreiro correndo embaixo, títulos dos blocos,
  legendas palavra por palavra (no X o vídeo começa sem som).
- **3D (three.js 0.170):** céu com estrelas, sol listrado que pulsa com o bumbo, chão quadriculado neon, montanhas em arame,
  telas com as capturas, rede de carteiras, cartões (texturas desenhadas a cada quadro) e o gráfico de velas. Brilho por
  cópias pequenas desfocadas, vinheta, linhas de varredura, grão e cortes de cena com clarão e fatias deslocadas.
- **Mandy:** quadros dos loops do site (`data/mandy_loops.json`, poses wave, idle, point e listening, 24 qps), na mesma
  posição do quadro original em todas as poses; troca de pose com um glitch curto (sem fusão); boca abrindo com a voz
  (`talkFrame` do `../common/talk.js`, com a pose point medida pelo `lips.py`).
- **Som:** música = estação SYNTHWAVE do site (motor do site); efeitos = só os do site, no volume do site (`swell`, `swoosh`,
  `wallet`, `token`, `tick`, `chime`, `rise`, `rev`, `blip`); voz 3,5 dB acima da música, que abaixa 4 dB quando ela fala.
- **Marcas:** o FOMO aparece só pelo nome (os termos dele pedem autorização por escrito para usar nome/logo em material
  promocional ligado a indicação; ver Fase D8b do CLAUDE.md). A logo do Altcoinist é a do site (`assets/bots/alt.*.webp`).

## Refazer

```
W=PASTA_DE_TRABALHO
python3 script.py                                      # vozes (ElevenLabs, Brittney) → audio/takes/voN.mp3 + .json (já gravadas)
python3 timeline.py                                    # tl.json (cenas, falas, poses, efeitos)
(cd ../w80-radio && node render_station.js "SYNTHWAVE" 66 $W/synth.f32 63)
(cd ../w90-radio-fm/video && node render_sfx.js swell swoosh wallet token tick chime rise blip rev)
python3 music.py $W/synth.f32                          # audio/mix.wav + viz.json (espectro, bumbo, boca)
(cd ../../nexora-mandy-film && python3 mandy_extract.py idle point listening wave)   # quadros PNG da Mandy (cópia em $W/mandy)
python3 lips.py $W/mandy $W/lips.json                  # linha dos lábios das 4 poses
node capturas.js $W/shots                              # com o site servido em 127.0.0.1:8177 (ver o arquivo)
(cd $W && npm i three@0.170.0)
export TV_THREE=$W/node_modules/three/build/three.module.js TV_MANDY=$W/mandy TV_LIPS=$W/lips.json TV_SHOTS=$W/shots
node rec.js preview 3.6,8,18.9,26.3,31.8,41.5,49.5      # prev/*.jpg
for i in 0 1 2 3; do node rec.js video $W/p$i.mp4 $(python3 -c "print($i*12.9, ($i+1)*12.9)") & done; wait
./mux.sh NEXORA-LIVE-TV-Show-16x9-EN.mp4 $W/p0.mp4 $W/p1.mp4 $W/p2.mp4 $W/p3.mp4
```

O `rec.js` serve a página com um servidor próprio (o three.js é módulo e não carrega por `file://`) e grava com o Chromium do
ambiente (WebGL por software); ~0,3 s por quadro, 4 partes em paralelo.
