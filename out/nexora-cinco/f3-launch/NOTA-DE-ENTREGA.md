# Minutes After Launch · nota de entrega

**Arquivos:** `NEXORA-Minutes-After-Launch.mp4` (1.560 quadros, 52,000 s), `NEXORA-Minutes-After-Launch.en.srt` (9 blocos) e `NEXORA-Minutes-After-Launch.X.txt` (post do roteiro sem alteração).

## Corte: versão narrada (take labial pendente)
Não há take com sincronia labial nem rig de visemas nesta sessão, só os loops silenciosos da Mandy.
Nas três falas em quadro, a boca fica atrás de uma tira de filme preta (película de edição com perfurações) que atravessa o quadro na frente dela.
- Os olhos ficam livres; a tira passa logo abaixo deles.
- A Mandy usa os trechos estáveis dos loops (parada: quadros 31–67; apontando: 30–76), com piscadas e respiração.
- Uma conferência automática percorreu todos os quadros das três falas: 417 quadros, nenhum com a boca descoberta.

Trechos que dependem de um take novo com boca:
- cena 1: 0:00.80–0:04.28;
- cena 3: 0:14.90–0:21.54;
- cena 6: 0:43.80–0:47.00.

## Dados (caso simulado, `BASE · SIMULATED REPLAY`, `TOKEN A`)
| Evento | UTC | Desde a abertura |
|---|---|---:|
| Pool aberto | 14:00:00 | +00:00 |
| Wallet A, 1º swap observado | 14:02:14 | +02:14 (134 s) |
| Wallet B, 1º swap observado | 14:17:40 | +17:40 (1.060 s) |
| Distância | — | **15:26** (926 s) |

- Offsets e distância conferidos por `assert` no `timeline.py` (14:02:14 − 14:00:00 = 2:14; 14:17:40 − 14:00:00 = 17:40; 17:40 − 2:14 = 15:26).
- O gráfico tem só dois marcadores (A e B); as etiquetas de tempo ficam junto dos nós.
- Na troca `UTC → TIME SINCE OPEN` a câmera fica parada; a hora absoluta continua numa linha secundária.
- Zoom nos 3 primeiros minutos: o eixo mantém os ticks e mostra a escala (`VIEW · FIRST 3 MIN`, `SCALE ×6,7 · 1 TICK = 15 S`).
- Direção do movimento: a seta dupla vai de A para B na escala de 20 minutos; no fim o cursor volta de B para o zero e a linha some da direita para a esquerda.

## Imagem
- Mesa de edição com luz azul profunda, papel milimetrado branco, acetato e timecode preto.
- Abertura com a bobina desfocada; câmera de cima que se inclina até ficar frontal quando a régua impressa vira a interface da NEXORA.
- O arrasto do cursor é a transição recorrente.
- Mandy com luz fria de um lado e luz quente de mesa do outro; figurino sem alteração de cor.
- O logo ocupa o zero da régua e termina em fundo azul.

## Voz (Brittney, eleven_multilingual_v2, uma tomada WAV por fala)
| Fala | Tomada | Velocidade | Posição | Ritmo |
|---|---|---|---|---|
| 1 (em quadro) | `vo1_g.wav` | 0.8 | 0.80–4.28 s | 138 ppm |
| 2 | `vo2_b.wav` | 0.9 | 6.70–12.04 s | 146 ppm |
| 3 (em quadro) | `vo3_g.wav` | 0.8 | 14.90–21.54 s | 136 ppm |
| 4 | `vo4_b.wav` | 0.9 | 23.80–28.68 s | 148 ppm |
| 5 | `vo5_b.wav` | 0.9 | 32.70–40.74 s | 127 ppm |
| 6 (em quadro) | `vo6_g.wav` | 0.8 | 43.80–47.00 s | 169 ppm |

A pronúncia foi conferida pelo Scribe: a tomada `vo4_g` dizia "Walid A" e foi trocada pela `vo4_b` ("Wallet A").

## Som
- Trilha original de 76 BPM em Ré menor: leito macio, grave discreto, piano elétrico curto e uma pulsação fina de semicolcheias que lembra a régua de edição.
- Cliques de mesa, atrito de acetato e marcador, ticks de régua nas linhas e nos eixos.
- Marca A: tick curto agudo; marca B: o mesmo timbre num tom mais grave.
- A trilha baixa quando a distância aparece (37,8 s) e fica só o leito no tempo de leitura.
- Última nota sobre o logo, com menos de um segundo.
- Voz acima da música durante as falas narradas: 10,9 / 11,3 / 11,7 dB; nas falas em quadro: 25,0 / 23,0 / 27,8 dB.
- Cada efeito foi medido contra a música e ficou audível; os efeitos de atrito sob as palavras foram baixados para não cobrir a voz.

## Verificação do master
**52,000 s**, 1.560 quadros, H.264 High 1920×1080, 30 fps CFR, yuv420p, BT.709; AAC 48 kHz estéreo.
**−15,1 LUFS** integrados, **−1,6 dBTP**.
Legenda em inglês embutida (mov_text) e queimada em caixa escura translúcida, legível sobre o papel branco e sobre o moletom; faststart; decodificação completa sem erros.
- 16 quadros-chave conferidos em tamanho de celular (390 px): a pergunta sobre a mesa, a inclinação até a vista frontal, a seleção, as duas linhas UTC, a troca para `TIME SINCE OPEN`, o zoom nos 3 primeiros minutos, o registro do swap, a vista de 20 minutos, `15:26 BETWEEN ENTRIES`, a saída e o logo.
- A etiqueta `BASE · SIMULATED REPLAY` fica legível em todas as cenas de produto.
- Sincronia: as legendas seguem as palavras do WAV final (tempos do Scribe); a fita sai da frente da boca só depois do fim da última fala (47,0 s), e a Mandy fica com os lábios em repouso.

## Capa sugerida
0:39–0:41: a vista de 20 minutos com os dois marcadores (`+02:14` e `+17:40`), a seta dupla e `15:26 BETWEEN ENTRIES`, com `BASE · SIMULATED REPLAY` no canto.
