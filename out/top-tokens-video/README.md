# NEXORA, Top tokens. Right now. (25/12/2026)

`NEXORA-Top-Tokens-en.mp4`: 40 s, 1920×1080, 60 qps, em inglês, sem voz. Estilo Apple: fundo preto, letras grandes, uma luz azul que pulsa com o bumbo.
Música original feita no `score.py` (120 BPM, Lá menor, bumbo em todo tempo), na mesma grade da imagem (`cues.json`, batida = 0,5 s).

| Batidas | O que aparece |
|---|---|
| 0–8 | Top tokens. Right now. (sem bateria; a música sobe) |
| 8–44 | do #10 ao #2, um token por compasso: o nome cai no 1º tempo, um número a cada meio tempo (valor, liquidez, volume 24 h, variação 24 h) |
| 44–52 | o #1, dois compassos (antes dele o bumbo para e entra uma virada) |
| 52–60 | a lista inteira, uma linha a cada meio tempo |
| 60–68 | Dev never sold. Real liquidity. Rescanned live. |
| 68–80 | NEXORA, nexorapons.app, data e hora da lista, "Not financial advice" |

- **Dados de verdade:** `data.js` abre o site deste repositório com as respostas ao vivo do nexorapons.app e lê as linhas numeradas do TOP TOKENS (a ordem é a do site); a variação de 24 h vem da mesma lista ao vivo. Lido às 9:38 PM ET de 25/12/2026.

## Refazer com a lista de outro dia
```
export NXV_WORK=/tmp/work; mkdir -p $NXV_WORK
node data.js; python3 score.py                 # a lista de agora; a música (só precisa do numpy)
node rec.js preview 5,9.8,50,56,65,78          # quadros por batida → prev/
JOBS=4 node rec.js all $NXV_WORK/raw.mp4       # ~1 min
ffmpeg -y -i $NXV_WORK/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -ar 48000 -c:a aac -b:a 320k -movflags +faststart NEXORA-Top-Tokens-en.mp4
```
A fonte (Inter) é a de `out/top10-video/fonts/`.
