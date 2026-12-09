# Same Symbol · nota de entrega

**Arquivos:** `NEXORA-Same-Symbol.mp4` (1.380 quadros, 46,000 s), `NEXORA-Same-Symbol.en.srt` (9 blocos) e `NEXORA-Same-Symbol.X.txt` (post do roteiro sem alteração + comentário fixado com os dois CAs).

## Corte: versão narrada (take labial pendente)
Não há take com sincronia labial nem rig de visemas nesta sessão, só os loops silenciosos da Mandy.
Nas três falas em quadro, a boca fica atrás do plano opaco branco do símbolo `WETH`, que faz parte do próprio cartão de vidro.
- Os olhos ficam livres e castanhos: o plano começa logo abaixo deles, e o vidro não tinge o rosto.
- A Mandy usa o trecho neutro do loop parado (quadros 28–74), com piscadas e respiração.
- Uma conferência automática percorreu todos os quadros das três falas: 329 quadros, nenhum com a boca descoberta.

Trechos que dependem de um take novo com boca:
- cena 1: 0:00.70–0:04.11;
- cena 4: 0:21.00–0:25.65;
- cena 6: 0:38.20–0:40.53.

## Dados (contratos públicos de WETH)
| Rede | Chain ID | CA na tela | Curto |
|---|---:|---|---|
| Base | 8453 | `0x4200000000000000000000000000000000000006` | `0x4200…0006` |
| Robinhood Chain | 4663 | `0x0Bd7D308f8E1639FAb988df18A8011f41EAcAD73` | `0x0Bd7…AD73` |

- Os dois endereços têm 42 caracteres em hexadecimal: conferidos por `assert` no `timeline.py` e conferidos de novo contra o TXT (comentário fixado igual ao filme).
- Cada CA aparece inteiro, em fonte monoespaçada e numa linha só:
  - Base: de 9,6 s a 13,0 s (3,4 s), com a câmera aproximando para ler no celular;
  - Robinhood Chain: de 16,3 s a 19,8 s (3,5 s), no mesmo tamanho;
  - os dois lado a lado na comparação (21–28 s), com início e fim visíveis.
- `COPY CONTRACT` → `COPIED ✓` no cartão da Base. O aviso mostra o valor copiado inteiro: `0x4200000000000000000000000000000000000006`.
- Ordem de leitura marcada pelo deslocamento da luz dourada: símbolo → `BASE · 8453` → CA.

## Imagem
- Laboratório branco sem horizonte, com luz de janela e caixilhos projetados.
- Cartões de vidro em perspectiva real, com refração do que está atrás:
  - vidro azul na Base e verde dessaturado na Robinhood Chain;
  - sombra fina sob cada ficha;
  - texto preto em planos opacos.
- Inserts a 45° que chegam quase de frente para a leitura.
- A troca de cartão é por encaixe de borda: a Base fecha pela borda esquerda e a Robinhood abre pela mesma borda.
- No fim, o reflexo do vidro vira uma faixa branca e termina no logo sobre fundo claro.

## Voz (Brittney, eleven_multilingual_v2, uma tomada WAV por fala)
| Fala | Tomada | Velocidade | Posição | Ritmo |
|---|---|---|---|---|
| 1 (em quadro) | `vo1_b.wav` | 0.9 | 0.70–4.11 s | 141 ppm |
| 2 | `vo2_g.wav` | 0.8 | 6.60–12.02 s | 133 ppm |
| 3 | `vo3_b.wav` | 0.9 | 13.60–18.45 s | 148 ppm |
| 4 (em quadro) | `vo4_g.wav` | 0.8 | 21.00–25.65 s | 155 ppm |
| 5 | `vo5_h.wav` | 0.75 | 29.60–33.73 s | 160 ppm |
| 6 (em quadro) | `vo6_g.wav` | 0.8 | 38.20–40.53 s | 155 ppm |

A pronúncia foi conferida pelo Scribe: "WETH" é dito como palavra.

## Som
- Trilha original de 72 BPM em Mi menor com nona: piano preparado (notas naturais, com borracha e com parafuso), leito de harmônicos de vidro e silêncio entre os movimentos.
- Som agudo no foco do símbolo (1,9 s).
- Trilha quase parada na comparação das fichas (20–29 s): só o leito.
- Clique seco na cópia (31,0 s) e duas notas curtas no `COPIED`.
- Nota de piano com harmônico de vidro no logo.
- Voz acima da música durante as palavras das falas em quadro: 17,6 / 13,0 / 18,5 dB.
- Cada efeito foi medido contra a música e ficou audível.

## Verificação do master
**46,000 s**, 1.380 quadros, H.264 High 1920×1080, 30 fps CFR, yuv420p, BT.709; AAC 48 kHz estéreo.
**−15,1 LUFS** integrados, **−1,9 dBTP**.
Legenda em inglês embutida (mov_text) e queimada em caixa escura translúcida (fundo claro); faststart; decodificação completa sem erros.
Os quadros-chave foram conferidos em tamanho de celular (390 px): os CAs dos inserts, as etiquetas de rede e as legendas continuam legíveis.

## Capa sugerida
0:22–0:24: os dois cartões `WETH` lado a lado, com `BASE · 8453` e `ROBINHOOD CHAIN · 4663` e os dois CAs inteiros.
