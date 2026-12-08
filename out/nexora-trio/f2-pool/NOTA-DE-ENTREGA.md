# Inside the Pool · nota de entrega

**Arquivos:** `NEXORA-Inside-the-Pool-Robinhood.mp4` (1.500 quadros, 50,000 s), `NEXORA-Inside-the-Pool-Robinhood.en.srt` (10 blocos) e `NEXORA-Inside-the-Pool-Robinhood.X.txt` (254 caracteres, texto do roteiro sem alteração).

## Corte: versão narrada
As três falas em quadro estão com a Mandy em enquadramento de reação, sem sincronia labial: não há take falado nem rig de visemas nesta sessão, só os loops silenciosos `point`, `listening` e `idle`.
Trechos que dependem de um take novo com boca:
- cena 1: 0:00.45–0:04.76 (`point`);
- cena 4: 0:18.90–0:25.22 (`listening`);
- cena 7: 0:43.25–0:45.89 (`idle`).

## Dados (valores congelados do snapshot)
- Par PONS/WETH na Robinhood Chain (chain ID 4663), Uniswap V3 segundo o DEX Screener.
- Pool 0x10CC6BD38112cAc182db90B6a71d8Bb5939526bA; CA do PONS 0x39dBED3a2bd333467115dE45665cC57F813C4571; quote WETH.
- Volume 24 h US$ 149.014,31 e liquidez US$ 1.161.964,40, em 08/12/2026 às 22:22 UTC (19:22 de Brasília).
- A identidade do par foi conferida no DEX Screener (`dexscreener_identity_check.json`). Os valores ao vivo já são outros; o filme usa os congelados e diz isso na tela.

## Voz (Brittney, eleven_multilingual_v2, uma tomada WAV por fala)
| Fala | Tomada | Velocidade | Posição | Janela | Ritmo |
|---|---|---|---|---|---|
| 1 | `vo1_c.wav` | 0.8 | 0.45–4.76 s | até 4.90 s | 167 ppm* |
| 2 | `vo2_f.wav` | 0.8 | 5.70–9.89 s | até 11.35 s | 143 ppm |
| 3 | `vo3_g.wav` | 0.72 | 12.35–16.92 s | até 17.85 s | 131 ppm |
| 4 | `vo4_c.wav` | 0.8 | 18.90–25.22 s | até 26.00 s | 142 ppm |
| 5 | `vo5_c.wav` | 0.8 | 27.30–33.24 s | até 33.85 s | 131 ppm |
| 6 | `vo6_b.wav` | 0.9 | 35.10–40.74 s | até 42.05 s | 149 ppm |
| 7 | `vo7_g.wav` | 0.72 | 43.25–45.89 s | até 47.70 s | 136 ppm |

\* A fala 1 tem 12 palavras numa janela de 4,45 s, então não cabe abaixo de ~160 ppm sem passar da janela.
Pronúncia conferida pelo Scribe (fala → texto). Na fala 1 ele transcreveu "pawn's" no lugar de "Pons", mas o som é o mesmo; a fala 2 foi regravada até dizer "Pons" com clareza.

## Som
- Trilha original de 102 BPM em Ré menor: toques secos curtos e graves suaves.
- Ticks na janela de 24 h, cortados em "same pool" (19,18 s).
- Nota longa sob a liquidez; a pulsação volta devagar no lado a lado (28–34 s).
- Som de superfície ao abrir a fonte e nota final simples em 48,4 s, depois da última palavra.
- Pergunta final isolada: a música fica 26,8 dB abaixo da voz.
- Voz contra música nas falas em quadro: 9,7 / 13,4 / 26,8 dB.

## Verificação do master
**50,000 s**, 1.500 quadros, H.264 High 1920×1080, 30 fps CFR, yuv420p, BT.709; AAC 48 kHz estéreo; **−15,2 LUFS**, **−1,9 dBTP**; legenda mov_text em inglês embutida e queimada; faststart; decodificação completa sem erros.
