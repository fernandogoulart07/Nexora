# SELECT YOUR SMART WALLET (23/12/2026)
28 s, 1080p60, só inglês, sem voz. Identidade do site (`../site-identity`) + jogo de luta + luzes amarelas (`gold.js`, padrão pedido pelo dono).
- `fighter.js` = lutador 3D articulado (serve para outros duelos: trocar `P1`, `P2`, `S1`, `S2` e `RND` no `film.js`). `score_fight.py` = trilha. `ideas.js` = os 3 quadros de ideia.
- Dados: `data.json` (notas de 19/12 Robinhood, 21/12 Base). Quem tem o número maior acerta o golpe. Carteiras com $HOUSE/$BAWK fora do elenco (podem ser do mesmo grupo).
- Gravar: `export NXV_WORK=PASTA; ../site-identity/mandy.sh; node rec.js preview 15,25.7; node rec.js video` (~15 min), depois
  `node ../site-identity/render_sfx.js tick blip swell chime rev pulse token wallet swoosh; python3 score_fight.py luta` e juntar com ffmpeg (não rodar a trilha junto com a gravação).
