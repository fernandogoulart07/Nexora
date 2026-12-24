# THE NAMESAKES (24/12/2026)

Vídeo do caso 011 do MANDY FILES, o terceiro pedido pelo dono em 24/12: "no outro quero um vídeo que alterne entre mostrar o site funcionando e o filme passando" (ver
`../the-suitcase/README.md`). 64 s, 1920×1080, 60 quadros por segundo, em inglês. `The-Namesakes-en.mp4`. É o único dos três casos novos aberto a todos.

**História (Robinhood Chain):** em dois dias saíram 52 tokens com só três nomes. Só o primeiro $SHAREHOLDER (`0x42e4…9da1`) ainda tem negociação de verdade: US$ 216.981 em 24 h, e os outros 11
somados, US$ 13.790. 11 $TENEV em 143 segundos; 28 $PONTE de 28 carteiras, e em 23 deles o dev vendeu. Números de `case.json`: blockchain em 24/12/2026 às 2:07 da manhã em Nova York (07:07 UTC),
negociação da DEX Screener às 2:43. A lição: nunca comprar pelo nome, comparar o endereço. Um nome igual não prova má-fé: enganar e correr atrás da mesma notícia são iguais na blockchain.

**Como alterna:**
| Trecho | O quê |
|---|---|
| 0 a 10,7 s | filme: a Mandy, as luzes se acendem, a fila de suspeitos, o título |
| 10,7 a 23,5 s | **site:** o MANDY FILES, rola pelos onze casos, a mão de luva vermelha abre o arquivo 011 e joga a cena; três toques, três cópias |
| 23,5 a 29,9 s | filme: a mesma parede em 3D, com as mesmas três placas viradas; a lâmpada vai de um em um até achar |
| 29,9 a 34,1 s | **site:** o verdadeiro, encontrado |
| 34,1 a 42,7 s | filme: os $TENEV aparecem no tempo real da corrida (comprimido); os 28 $PONTE, e 23 caem |
| 42,7 a 49,1 s | **site:** o dossiê: gráficos, hashes e a tabela inteira |
| 49,1 a 64 s | filme: os dois endereços comparados caractere por caractere, a Mandy com a lupa, o letreiro |

**O site é o de verdade:** `site.js` abre o `index.html` do repositório, com o relógio movido quadro a quadro (`../scan-flow-video/vclock.js`) e um mouse de verdade. Uma coisa só é fixada: a página embaralha
os 12 suspeitos por sorteio, e na gravação eles ficam na mesma ordem da parede em 3D. O cursor é a mão da Mandy, desenhada pelo motor do filme (`cursor.js` + `cursor_png.py` → `cursor.png`).
**A passagem** entre os dois é uma tira de película que rola na janela do projetor (`comp.py`).

**Voz:** só falas que já estavam gravadas (`VO` em `acting.py`). **Rosto da Mandy:** um quadro sim, um não, e o do meio interpolado por fluxo óptico. **Música:** original, um cânone em lá menor, 112,5 por
minuto: um instrumento tem a melodia e um compasso depois outro toca as mesmas notas, como os xarás; quando o verdadeiro aparece, o trompete com surdina fica com ela sozinho.

## O que é novo em relação ao 010
| Arquivo | O que faz |
|---|---|
| `lineup.js` | a parede com as medidas, os 28 suspeitos, as placas que viram e o quadro de letras |
| `site.js`, `cursor.js`, `cursor_png.py` | a gravação da página e a mão que clica |
| `comp.py` | a montagem: filme, página com as legendas, a tira de película e o som |
| `rec.js caps` | as legendas que ficam por cima da página |

## Gravar de novo
```
python3 acting.py takes; for s in n1 n2; do python3 acting.py half $s; python3 acting.py fill $s; python3 acting.py tex $s; done; python3 acting.py poses; python3 lash.py
bash build.sh; node info.js; python3 score.py; node fx.js; python3 mix.py
node site.js all; node rec.js caps          # a página (1.479 quadros) e as legendas
node rec.js part 0,1,2 …                    # 19 pedaços de filme
python3 comp.py                             # python3 comp.py 640,1410 mostra só esses quadros
```
