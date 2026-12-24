# NEXORA, "What's new" (atualizações de 23/12/2026)

`NEXORA-Whats-New-en.mp4`: 84 s, 1920×1080, 60 qps, em inglês, sem voz. Minimalista (fundo branco ou preto, uma ideia por vez, letras grandes),
com trechos do site real e a música em cima das batidas (120 BPM, batida = 0,5 s).

| Batidas | O que aparece |
|---|---|
| 0–8 | Paste. Scan. Know. → NEXORA, What's new. |
| 8–16 | The scan queue. Now faster. |
| 16–40 | terminal da Mandy: Hold 250,000 $NEXORA → Unlocked → cola um token, cola uma carteira |
| 40–60 | as 5 TVs laterais ao vivo, depois a página do scan e a resposta |
| 60–84 | o Top 10 sempre vigiado, OVERDRIVE #1, os 5 tokens da Base e os 5 da Robinhood que estavam no Top 10 |
| 84–104 | o mapa real mudando de cor; no topo → em observação → de volta → rejeitado |
| 104–136 | $HRGL (#1 até acharmos a venda de uma carteira ligada ao dev); os rejeitados seguem investigados, com o motivo à vista |
| 136–144 | volume lido de acordo com o mercado, por market cap e por rede (sem números) |
| 144–160 | CABALS → MANDY FILES com o chapéu da Mandy, sem spoiler |
| 160–168 | NEXORA |

- **Dados de verdade:** `scan_run.cjs` roda a fila de verdade (5 análises ao mesmo tempo) → `data/run.json` (guardado comprimido em `data/run.json.gz`, até a resposta do 1º token); `data/top_*.json` são estados reais do TOP 10
  AO VIVO em 23/12. A ordem do Top 10 é a das 22:47 UTC. O $OVRD estava em 1º em 60 de 73 versões da lista lidas ao longo do dia.
- **Não revela o sistema:** o que cada fase lê, os cortes e o volume ficam desfocados ou fora do quadro (`css` em `clips.js`, partes em `regs.json`).
- A carteira conectada da gravação é simulada (endereço inventado, saldo de 412.500 $NEXORA). As análises foram encurtadas (está escrito na tela).

## Gravar de novo
```
python3 -m http.server 8765 --bind 127.0.0.1        # na raiz do repositório
export NXV_WORK=/tmp/work
for c in term tvs queue map why; do node site.js rec $c $NXV_WORK; done     # trechos do site (SEG=a-b divide um trecho)
(cd hat && npm i three@0.170.0 && node shot.js $NXV_WORK/hat/h "rx,ry,rz" …)  # chapéu: 60 poses → hat/000.png…059.png, 1260×840
python3 score.py                                    # música → audio/mix.wav
node rec.js preview 5,17,30                         # quadros por batida → prev/
JOBS=4 node rec.js all NEXORA-Whats-New-en.mp4
```
`anim.js` é função pura do tempo (`__frame(t)`), então os pedaços são gravados em paralelo. Fonte: Inter (OFL, `fonts/LICENSE.txt`).
