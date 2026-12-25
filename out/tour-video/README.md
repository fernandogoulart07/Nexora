# The full tour (25/12/2026)

Pedido do dono: "Faz um vídeo tour mostrando todo o site, já que ele foi todo atualizado. Mostra as funções do site, mostre que eu queimei supply (e quanto gastei recomprando). Mostre que apesar do mcap ter caído vou continuar construindo, live on Pons".

`NEXORA-The-Tour-en.mp4`: 100 s, 1920×1080, 60 qps, texto em inglês, −15 LUFS.

| Tempo | O que mostra |
|---|---|
| 0:00 | A Mandy recebe: uma carteira, um token ou um passeio? (a fala de abertura do ROADMAP dela) |
| 0:06 | A entrada da BETA 1.1 e o site |
| 0:10 | 1. Wallets · 2. Tokens · 3. Dev wallet · 4. Red flags · 5. Live scan e as cinco TVs · 6. Mandy no terminal e o ROADMAP · 7. Radio (quatro estações com a música delas) |
| 0:51 | No celular; o que é grátis e o que os 250 mil $NEXORA abrem |
| 0:55 | 8. MANDY FILES: o filme de abertura, o escritório, os casos 012 e 011, e o caso 007, que é o do próprio dev |
| 1:12 | Quanto o dev pagou, zero vendas, a queima, e a compra depois dela |
| 1:21 | O market cap caiu 73%; as 151 atualizações do site nos mesmos nove dias |
| 1:30 | Still building. Live on Pons. |

## De onde vêm os números
- **Do dev:** `python3 data.py read` lê na blockchain a carteira que lançou o $NEXORA (`0xc7cc…20c5`) → `data/chain.json` e `data/tour.json`. O programa para se achar qualquer saída que não seja a queima. Valores em ETH = o que entrou no pool (as taxas não contam); dólar = o preço do ETH na Coinbase na hora de cada compra. **Só essa carteira:** se houve recompra por outra, ela não está aqui.
  Em 25/12: 18.591.302 no lançamento (0,032 ETH, US$ 47), 7 recompras (0,0794 ETH, US$ 118), 41.546.707 queimados em 22/12 (4,15% da oferta, tudo o que ela tinha comprado), nenhuma venda, e mais 252.350 comprados em 23/12.
- **Market cap:** velas de hora do GeckoTerminal; depois da queima, a oferta conta sem os tokens queimados.
- **Atualizações:** commits do `main` sem os merges, por dia de Nova York (`data/commits.txt`).
- **Do site:** telas de verdade, com as respostas da API de 25/12, 20:38 UTC. O scan é um de 24/12, acelerado; as TVs são 12 minutos de verdade, acelerados. O vídeo diz isso na tela, e diz que estar na lista não é sinal de compra.
- **Envelhece:** "1,873 wallets checked" e "164 made the map" são do site de 25/12. Se o mapa mudar antes de postar, gravar `intro`, `wal`, `top` e `phone` de novo e trocar os dois números na cena das wallets do `tour.js`.

## Som
`music.py`: música própria em ré menor que termina em fá maior, 120 BPM. No rádio, as estações do site pelo motor do próprio site; no MANDY FILES, o som do filme de abertura e a banda do site. As falas são gravações que já existiam (nenhuma nova). Efeitos: só os do site.

## Refazer
```
export NXV_WORK=/tmp/work
python3 data.py read                         # os números de agora
bash record.sh; node site.js rec tvs         # as telas do site (~10 min); as TVs pedem o registro api/tvlog.txt
HAT=0 python3 mandy.py wave $NXV_WORK/clips && HAT=0 python3 mandy.py present $NXV_WORK/clips
python3 pics.py dance chill robot metal aku && python3 pics.py lamp    # a Mandy dançando e o filme de abertura
python3 music.py                             # audio/tour.wav e data/eq.json
node rec.js preview tour 20,40,88            # quadros por batida (meio segundo) → $NXV_WORK/prev
JOBS=4 node rec.js all tour cheio.mp4       # ~7 min; ONLY=6,7 refaz só esses pedaços (101 MB)
ffmpeg -i cheio.mp4 -c:v libx264 -crf 20 -maxrate 14M -bufsize 28M -c:a copy -movflags +faststart NEXORA-The-Tour-en.mp4    # 60 MB
```
As respostas da API ficam em `$NXV_WORK/api/` (`activity`, `market`, `tv`, `scan`, `wallets`, `passed` e um `dv_<token>` por mapa do dev, em JSON); `tvlog.txt` é o `/api/scan?tv=1` lido a cada 8 s.
Os quadros, as respostas da API e o som não vão para o repositório. Precisa de Playwright, ffmpeg e FluidSynth (com o MuseScore General). Fonte Inter (OFL). `data/pons.png` é o logo do site da Pons.
