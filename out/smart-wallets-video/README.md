# SELECT YOUR SMART WALLET (23/12/2026)
28 s, 1080p60, só inglês, sem voz. Identidade do site (`../site-identity`) + jogo de luta + luzes amarelas (`gold.js`, padrão pedido pelo dono).
- `fighter.js` = lutador 3D articulado (serve para outros duelos: trocar `P1`, `P2`, `S1`, `S2` e `RND` no `film.js`). `score_fight.py` = trilha. `ideas.js` = os 3 quadros de ideia.
- Dados: `data.json` (notas de 19/12 Robinhood, 21/12 Base). Quem tem o número maior acerta o golpe. Carteiras com $HOUSE/$BAWK fora do elenco (podem ser do mesmo grupo).
- Gravar: `export NXV_WORK=PASTA; ../site-identity/mandy.sh; node rec.js preview 15,25.7; node rec.js video` (~15 min), depois
  `node ../site-identity/render_sfx.js tick blip swell chime rev pulse token wallet swoosh; python3 score_fight.py luta` e juntar com ffmpeg (não rodar a trilha junto com a gravação).

## Versões em 16 bits (23/12/2026)
- `NEXORA-Select-Your-Smart-Wallet-16bit-en.mp4` (28 s): a mesma luta, em pixel; no fim a Mandy entrega o troféu.
- `NEXORA-Smart-Wallet-Grand-Prix-16bit-en.mp4` (32 s, 150 BPM): corrida original no clima dos jogos do Super Nintendo; Mandy no box e no pódio. A distância entre os carros é o lucro realizado acumulado de cada carteira (posições fechadas do `data.json`, ajustadas ao total do site), de 19/11 a 19/12/2026. São 6 carteiras escolhidas pelo histórico completo, não o ranking de lucro.
- `16bits/px.js` = motor (tela 384×216 ampliada 5×, 5 bits por canal, sprites do 3D, Mandy em pixels, letras); `16bits/fight.js`, `16bits/race.js` = filmes; `16bits/moves.js` = golpes copiados do `film.js`.
- `node rec16.js fight|race preview 3,9.5` (batidas) · `node rec16.js fight|race video` (~50 s) · `python3 score16.py fight|race` (~1 min) · juntar com o ffmpeg. Precisa de `$NXV_WORK` com `m60/present`, `m60/point` (quadros da Mandy) e `sfx/`.
