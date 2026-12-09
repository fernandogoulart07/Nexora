# The Weight of a Wallet · nota de entrega

**Arquivos:** `NEXORA-The-Weight-of-a-Wallet.mp4` (1.620 quadros, 54,000 s), `NEXORA-The-Weight-of-a-Wallet.en.srt` (11 blocos) e `NEXORA-The-Weight-of-a-Wallet.X.txt` (texto do roteiro sem alteração).

## Corte: versão narrada (take labial pendente)
Não há take com sincronia labial nem rig de visemas nesta sessão, só os loops silenciosos da Mandy (`idle` e `point`).
Seguindo o roteiro, nas três falas em quadro a boca fica atrás de um objeto do cenário: a régua de aço escovado, desfocada em primeiro plano.
Uma conferência automática percorreu todos os quadros das três falas: 462 quadros, nenhum com a boca descoberta.

Trechos que dependem de um take novo com boca:
- cena 1: 0:00.50–0:05.47 (`idle`);
- cena 3: 0:15.00–0:20.35 (`point`);
- cena 6: 0:44.90–0:49.40 (`point` → `idle`).

## Dados (exemplo simulado, rotulado na tela: `ROBINHOOD CHAIN · SIMULATED EXAMPLE`)
- Token A: 3 ligações, notas 96, 91 e 83. Média das 3 maiores = 90,0.
- Token B: 5 ligações, notas 78, 72, 66, 62 e 60. Média das 3 maiores (78, 72, 66) = 72,0.
- Os dois resultados são conferidos por `assert` no `timeline.py`.
- Na tela: `3 LINKS` / `5 LINKS`, `TOP 3 WALLET SCORES`, `(96 + 91 + 83) / 3 = 90.0` e `(78 + 72 + 66) / 3 = 72.0`.
- A pílula `WALLET QUALITY · 35% OF TOKEN SCORE` aparece com a barra de composição e `OTHER FACTORS`.
- O filme não mostra nota final de token.

## Voz (Brittney, eleven_multilingual_v2, uma tomada WAV por fala)
| Fala | Tomada | Velocidade | Posição | Ritmo |
|---|---|---|---|---|
| 1 (em quadro) | `vo1_a.wav` | 1.0 | 0.50–5.47 s | 157 ppm |
| 2 | `vo2_b.wav` | 0.9 | 6.85–11.70 s | 161 ppm |
| 3 (em quadro) | `vo3_e.wav` | 0.85 | 15.00–20.33 s | 135 ppm |
| 4 | `vo4_b.wav` | 0.9 | 23.55–30.18 s | 100 ppm |
| 5 | `vo5_a.wav` | 1.0 | 34.60–40.51 s | 142 ppm |
| 6 (em quadro) | `vo6_g.wav` | 0.8 | 44.90–49.40 s | 160 ppm |

A pronúncia foi conferida pelo Scribe (transcrição da fala).
Nas tomadas `vo2_a` e `vo2_e` a palavra "Nexora" saiu como "Nexira". Por isso a fala 2 usa a `vo2_b`, transcrita como "Nexora".

## Som
- Trilha original de 84 BPM em Lá menor: feltro, metal e baixo discreto.
- Moedas de cobre em cada disco, trava metálica nas réguas, números na conta e dobra do painel na cena 5.
- O baixo abaixa nas falas em quadro.
- No fim, uma única nota longa sustentada sob o logo.
- Voz contra música nas falas em quadro: 20,7 / 13,4 / 17,3 dB.
- Cada efeito foi medido contra a música (`common/sfxcheck.py`) e ficou audível.

## Verificação do master
**54,000 s**, 1.620 quadros, H.264 High 1920×1080, 30 fps CFR, yuv420p, BT.709; AAC 48 kHz estéreo.
**−15,0 LUFS** integrados, **−1,9 dBTP**.
Legenda em inglês embutida (mov_text) e queimada; faststart; decodificação completa sem erros.
Os quadros-chave foram conferidos também em tamanho de celular (390 px de largura): números, legendas e rótulos continuam legíveis.

## Capa sugerida
0:30–0:34: as duas contas resolvidas (`90.0` e `72.0`) sobre a régua de 0 a 100.
