# NEXORA, Today's Top 10, reviewed (24/12/2026)

`NEXORA-Top-10-Reviewed-en.mp4`: 40 s, 1920×1080, 60 qps, em inglês, sem voz. Estilo Apple, Mandy no 1º quadro, horas de Nova York (ET), música original e calma (60 BPM, piano e cordas, sem bateria).

| Batidas (½ s) | O que aparece |
|---|---|
| 0–8 | Mandy: Today's Top 10. Reviewed. |
| 8–16 | o mapa TOP TOKENS do site; os dez acendem na ordem da lista |
| 16–24 | The best today: $DOTS +76%, $FLIP +62%, $JELLY +50% |
| 24–32 | The worst today: $OLWEN −47%, $ORS −32%, $KERB −30% (preço sozinho não tira ninguém) |
| 32–52 | Overdrive: um ponto por carteira que ainda segura (176). X sumiu, site sumiu, a luz apaga: The dev disappeared. The community was left behind. |
| 52–60 | a ficha do $OVRD no site: Red flag. Out for good. |
| 60–68 | Every token. Every 24 hours. |
| 68–80 | Mandy, NEXORA, nexorapons.app, @nexora_Pons |

- **Dados de verdade, lidos às 5:54 PM ET:** a ordem é a do site (`shots.js`), preço de 24 h da DEX Screener, X e site de cada um lidos pelo `scripts/radar/project_check.py`, donos do $OVRD pelo GoPlus.
- O vídeo **não diz que o dev do $OVRD vendeu**: a blockchain não mostra venda, e isso está escrito na tela.
- A ficha com a RED FLAG é a do site com esta mudança publicada.

## Refazer com o top 10 de outro dia
```
export NXV_WORK=/tmp/work
printf '%s\n' "scan present 5" "scan wave 4.6@0.7" | xargs -P 2 -I{} sh -c "python3 ../scan-day-video/mandy.py {} $NXV_WORK"
node shots.js; python3 data.py; python3 score.py       # fotos do site, números, música
node rec.js preview 0,12,30,50                         # quadros por batida → prev/
JOBS=4 node rec.js all NEXORA-Top-10-Reviewed-en.mp4
```
Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy`, `soundfile` e `opencv-python-headless`. As fotos (`img/`) não vão para o repositório. Fonte: Inter (OFL, `fonts/LICENSE.txt`).
