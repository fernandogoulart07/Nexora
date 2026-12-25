# THE FASTEST HAND (24/12/2026)

Filme 3D do caso 010 do MANDY FILES, o segundo dos três pedidos pelo dono em 24/12 (ver `../the-suitcase/README.md`). 76 s, 1920×1080, 60 quadros por segundo, em inglês.
`The-Fastest-Hand-en.mp4`.

**História (Robinhood Chain):** um contrato compra tokens que acabaram de nascer, mais rápido do que qualquer pessoa, e vende tudo. No filme ele é uma mão de latão numa mesa de jogo; cada
token é uma moeda, e a Mandy senta para o duelo. Números de `case.json`, lidos na blockchain em 24/12/2026 às 2:07 da manhã em Nova York (07:07 UTC), contrato
`0xd79f7ca93c152381dcfe57edad98e4edf7ab4eda`: 127 tokens em dois dias, compra mediana 1,5 s depois do lançamento, vendeu os 127; 27 ganhos e 100 perdas, e os cinco melhores pagam o resto (+0,31 ETH
no total); 18 carteiras apertam o botão de comprar e só uma vende. A lição: abrir as primeiras negociações e olhar os segundos.
Endereço não é nome: nunca dizer de quem é a mão.

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`). A cota da ElevenLabs volta por volta de 03/01/2027.

**Rosto da Mandy:** calculado um quadro sim, um não (todos enquanto uma pálpebra se mexe); o do meio é interpolado por fluxo óptico entre os dois vizinhos (`acting.py half` e `fill`).

**Música:** original, em ré menor, 120 por minuto: duas cordas a galope, relógio de madeira, gaita e um assobio (flauta). A melodia começa com três notas que acabam antes de alguém ouvir: é a mão. O que a
máquina faz é ferro (bigorna, tambor de freio, catraca). Instrumentos gravados de verdade (CC0).

## O que é novo em relação ao 009
| Arquivo | O que faz |
|---|---|
| `saloon.js` | a mão de latão com motores e engrenagens, a mesa de feltro, o relógio de bolso aberto, os 18 botões, o quadro de fichas que viram, a fita com os segundos e a placa do contrato |
| `film_head.js` + `film_tail.js` + `film_scenes.js` → `bash build.sh` → `film.js` | cenários, instantes e cenas |
| `acting.py` | as quatro tomadas da Mandy, h1 a h4 |
| `score.py`, `fx.js`, `mix.py` | partitura, ruídos (novos: `brass`, dedo de latão na mesa, e `servo`, os motores do pulso) e mixagem (−14 LUFS) |

Gravar de novo: igual ao 009, com as tomadas h1 a h4 e 38 pedaços de 120 quadros.

## Revisão de 25/12/2026
Trechos refeitos: 0, 1, 28, 29 e 35 a 37. Legendas fora da boca da Mandy, a piscadela sem a sombra da mão e o cartão final com `nexorapons.app/mandyfiles/010`. Legenda do post: `../legendas-x.md`.
