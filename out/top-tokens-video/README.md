# NEXORA, Top tokens. Right now. — com o $WETO em destaque (25/12/2026)

`NEXORA-Top-Tokens-en.mp4`: 42 s, 1920×1080, 60 qps, em inglês, sem voz. Estilo Apple (preto, letras grandes) misturado com o site de verdade.
Música original feita no `score.py` (120 BPM, Lá menor), na mesma grade da imagem (`cues.json`, batida = 0,5 s).

| Batidas | O que aparece |
|---|---|
| 0–8 | sem bateria: "One token / did this." e o número sobe de 0 a +393% com a virada |
| 8–16 | a queda: $WETO, +393% in 24 hours, e a linha de preço das últimas 24 h se desenha |
| 16–24 | o site: o mapa TOP TOKENS inclinado, a câmera mergulha na bolha do $WETO, o cursor clica nela no corte |
| 24–32 | a página dele no site: da bolha para as carteiras em volta, depois o painel (PASSED THE FILTER, HIGH VOLUME) |
| 32–40 | a lista de checagens do próprio site rolando à direita; à esquerda, um ✓ a cada dois tempos |
| 40–48 | $WETO +393% in 24 hours. A watchlist. Not a recommendation. |
| 48–52 | a bateria para: "The top ten. / Right now." |
| 52–72 | os dez do site, do #10 ao #1, dois tempos cada; o token em destaque passa em verde |
| 72–84 | NEXORA, nexorapons.app, data e hora |

- **Dados de verdade (9:44 PM ET de 25/12/2026):** `data.js` lê a lista numerada do TOP TOKENS no site (com as respostas ao vivo do nexorapons.app); `shots.js` fotografa o mapa, a página do token e o painel (3×) e grava onde cada coisa está; `chart.py` baixa as velas de 15 min do pool (GeckoTerminal).
- **O que o vídeo não diz:** que a NEXORA achou o token antes da alta. Ele entrou na lista às 17:31 UTC de 25/12, já no meio da subida; do preço de entrada até a gravação estava −26%. O "+393%" é a variação de 24 h da DEX Screener na hora da leitura (o pico do dia foi bem maior, e o número muda a cada minuto).
- Cada ✓ da cena das checagens só aparece se a linha correspondente está marcada na lista do site (`data/site.json` → `checks`).

## Refazer com outro token ou outro dia
```
export NXV_WORK=/tmp/work; mkdir -p $NXV_WORK
node data.js; node shots.js '$WETO'; python3 chart.py '$WETO'    # lista, fotos do site (img/, fora do git), velas
# cues.json → "hero": o token em destaque
python3 score.py                                                  # a música (só precisa do numpy)
node rec.js preview 1,6.5,9,20,28,35,42,49,59,65,74                       # quadros por batida → prev/
JOBS=4 node rec.js all $NXV_WORK/raw.mp4                          # ~1,5 min
ffmpeg -y -i $NXV_WORK/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -ar 48000 -c:a aac -b:a 320k -movflags +faststart NEXORA-Top-Tokens-en.mp4
```
A fonte (Inter) é a de `out/top10-video/fonts/`.
