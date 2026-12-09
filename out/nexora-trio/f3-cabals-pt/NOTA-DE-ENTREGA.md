# Cabals (PT-BR) · nota de entrega

**Arquivos:**
- `NEXORA-Cabals-Conceito-Base-Robinhood-PT.mp4` (1.860 quadros, 62,000 s), com a legenda pt-BR desenhada na imagem e uma faixa de legenda pt-BR embutida (pode ser desligada);
- `NEXORA-Cabals-Conceito-Base-Robinhood-PT.pt-BR.srt` (15 blocos);
- `NEXORA-Cabals-Conceito-Base-Robinhood-PT.X.txt` (255 caracteres).

É a versão em português do filme **Cabals** (mesmo roteiro, mesma fixture, mesma montagem de 62 s). Áudio e legenda vão marcados como `por` / Português (Brasil).

**Prévia de conceito com dados simulados.** `CABALAS · PRÉVIA DE CONCEITO` e `DADOS SIMULADOS` ficam na tela do começo ao lockup, e o lockup final repete as duas.

## O que foi traduzido
- **Fala e legenda:** roteiro adaptado para português do Brasil, com frases curtas para caber nas mesmas janelas do filme em inglês.
- **Textos da tela:**
  - menu: Visão geral, Carteiras, Tokens, Cabalas, Linha do tempo;
  - lançamentos: LANÇAMENTO A/B/C, ENTRADAS INICIAIS, JANELA 0–8s, PRIMEIRA ENTRADA APÓS A ABERTURA, ENTRADAS TARDIAS, 6 CARTEIRAS RECORRENTES · 3 LANÇAMENTOS;
  - cartão de revisão: POSSÍVEL GRUPO · REVISAR, TEMPO DE ENTRADA INICIAL REPETIDO, ABRIR EVIDÊNCIAS;
  - registros: REGISTROS DE ENTRADA · SIMULADOS, VER REGISTRO DO SWAP.
- **"Cabals" virou "cabalas"**, como na tradução em português do site (`scripts/i18n/pt.py`). Lido em português, "Cabals" saía como "cabais".
- **Ficam como estão:** NEXORA, Base, Robinhood Chain, swap, os IDs W-01…W-12 e os tempos (+3.7s).
- **Ajustes de espaço:**
  - os rótulos longos dos registros (cena 7) ficam empilhados;
  - "MERCADO SIMULADO" desceu para a linha da rede nos cartões dos lançamentos;
  - o botão "ABRIR EVIDÊNCIAS" ficou um pouco mais largo.

  A versão em inglês não mudou.

## Corte: versão narrada
As três falas em quadro estão com a Mandy em enquadramento de reação, sem sincronia labial: só existem os loops silenciosos `idle` e `listening`.
Trechos que dependem de um take novo com boca:
- cena 1: 0:00.50–0:05.23 (`idle`);
- cena 6: 0:38.20–0:44.96 (`listening`);
- cena 8: 0:55.85–1:00.24 (`idle`).

## Voz: Mandy em português (Jessica com sotaque brasileiro)
- Cada fala é gravada pela **Raquel** (brasileira nativa, `eleven_multilingual_v2`).
- Depois é convertida para o timbre da **Jessica** (`eleven_multilingual_sts_v2`, fala → fala), a mesma voz PT do site.
- A conversão mantém a duração e o sotaque brasileiro (regra do dono: nunca português de Portugal). Os tempos das palavras vêm da gravação da Raquel.

| Fala | Texto | Tomada | Velocidade | Posição | Ritmo |
|---|---|---|---|---|---|
| 1 | Seis carteiras entraram cedo em três lançamentos simulados. Repare no tempo delas. | `vo1_a` | 1.0 | 0.50–5.23 s | 152 ppm |
| 2 | Imagine uma tela de cabalas na Nexora. Comece com doze carteiras em duas redes. | `vo2_h` | 0.9 | 6.35–11.40 s | 166 ppm |
| 3 | O lançamento A tem sete entradas na janela destacada. Siga cada carteira. | `vo3_c` | 1.0 | 14.10–19.12 s | 143 ppm |
| 4 | O lançamento B troca um endereço desse grupo inicial. Seis códigos se repetem. | `vo4_a` | 1.0 | 22.35–27.56 s | 150 ppm |
| 5 | O lançamento C troca de novo o endereço extra. As mesmas seis continuam alinhadas. | `vo5_b` | 0.9 | 30.30–36.01 s | 147 ppm |
| 6 | Esse tempo repetido marca um grupo que vale revisar. Eu começaria abrindo os registros de swap. | `vo6_b` | 0.9 | 38.20–44.96 s | 142 ppm |
| 7 | Selecione uma carteira para ver o tempo de entrada e os lançamentos que geraram o alerta. | `vo7_e` | 0.8 | 47.65–54.02 s | 151 ppm |
| 8 | Se a gente construir isso, que evidência você ia querer ver depois? | `vo8_e` | 0.8 | 55.85–60.24 s | 164 ppm |

- Fala 8: pausa extra de 0,2 s depois de "isso,".
- O ritmo em palavras por minuto fica um pouco acima do inglês porque as palavras em português são mais curtas. A duração de cada fala é parecida com a do inglês.
- Pronúncia conferida pelo Scribe (fala → texto, em português): as oito falas voltaram com o texto do roteiro. Ele escreveu "12" para "doze" e "pra" para "para".

## Som
- Mesma trilha original do filme em inglês: 84 BPM, Dó menor, as seis notas dos IDs e o som próprio das entradas extras.
- Os efeitos seguem as palavras da fala em português.
- Master em −15,0 LUFS, pico verdadeiro −1,9 dBTP.
- Voz contra música nas falas em quadro: 14,7 / 21,0 / 22,6 dB.

## Capa sugerida para o X
O quadro de 0:35: as três trilhas, os seis IDs em dourado, `6 CARTEIRAS RECORRENTES · 3 LANÇAMENTOS` e a etiqueta de conceito.
