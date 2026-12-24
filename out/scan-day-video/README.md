# NEXORA, o scan de 24/12/2026

`NEXORA-Todays-Scan-en.mp4`: 46 s, 1920×1080, 60 qps, em inglês, sem voz, 120 BPM. Mesmo estilo do "What's new" que o dono aprovou (minimalista, estilo Apple), com a Mandy
já no 1º quadro e as horas em Nova York (ET).

| Batidas | O que aparece |
|---|---|
| 0–8 | Mandy: You slept. She scanned. |
| 8–24 | 1,659 wallets: um ponto por carteira (79 × 21) → 30 dias de operações de cada → 150 made the map → 60 in. 45 out. |
| 24–40 | 1,064 tokens (56 × 19; 752 Robinhood, 312 Base) → market, contract, sellers, dev → 52 passed the filter |
| 40–52 | o site real com as 5 TVs → Five at a time → Since 8:53 this morning |
| 52–60 | $WALV (o cartão que está no site), $CSM e $BELL: reprovados, com o motivo |
| 60–68 | 15 more tokens → 4 passed: $FLIP, $SIGIL, $KERB, $MORPH |
| 68–78 | The Top 10 → Five are new today |
| 78–92 | And she is still scanning → NEXORA, nexorapons.app, @nexora_Pons |

- **Dados de verdade (`data.py` → `data/day.json`):** cada ponto é uma carteira ou um token de `data/nexora_wallet_scores.json`, `nexora_token_radar.json` e `nexora_token_radar_base.json`, na ordem do
  endereço, e cai na checagem em que caiu de verdade. A rodada das TVs (`live_round.json`) e o Top 10 (`live_top10.json`, 11:26 AM ET) foram lidos do site em 24/12.
- **As TVs** mostram uma análise de verdade (`scan_run.cjs`, a mesma fila do site, com 5 endereços daquele dia), encurtada; está escrito na tela. O texto da fase fica desfocado.
- A linha LIVE ACTIVITY do painel fica escondida na gravação: naquela hora o robô das carteiras estava sendo religado e ela dizia DELAYED.
- Nada de pesos nem cortes (Fase V). "Passou no filtro" vem sempre com "is not a buy signal".
- Ficaram de fora $SONY e $DJT, reprovados no mesmo dia: o nome confunde com o das empresas.

## Gravar de novo
```
python3 -m http.server 8765 --bind 127.0.0.1                        # na raiz do repositório
export NXV_WORK=/tmp/work
printf '%s\n' "scan present 5" "scan thinking 5" "scan wave 4.6@0.7" | xargs -P 2 -I{} sh -c "python3 mandy.py {} $NXV_WORK"
python3 data.py; python3 score.py                                   # números; música → audio/mix.wav
WARP=640 node site.js rec tvs $NXV_WORK; node site.js rec why $NXV_WORK
node rec.js preview 0,17,38                                         # quadros por batida → prev/
JOBS=4 node rec.js all NEXORA-Todays-Scan-en.mp4
```
Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy`, `soundfile` e `opencv-python-headless`. Fonte: Inter (OFL, `fonts/LICENSE.txt`).
