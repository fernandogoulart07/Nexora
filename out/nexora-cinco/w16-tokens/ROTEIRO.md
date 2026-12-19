# NEXORA · Top Tokens (14,5 s, 16:9, inglês, sem voz)

Curta no estilo do `w14-buy`. Pedido do dono: "mostrando o top tokens e abrindo eles, mostrando as carteiras conectadas
nele". Dados simulados e tokens fictícios ($TOKEN A…), com o selo ILLUSTRATIVE SIMULATION · FICTIONAL TOKENS.

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, TOP TOKENS em dourado, RADAR · GALAXY · WALLETS |
| 1–3,5 | mapa de tokens (esferas escuras com aro dourado; anel colorido = momento) e o RADAR ao lado (#1 a #5 com NEW LAUNCH, STRONG VOLUME, AT SUPPORT, GRADUATED, NEW TICKER); busca "top tokens · robinhood chain" com PASSED THE FILTER; trava no $TOKEN A (WALLETS 12, HOLDING 9, FDV $84K); clique em OPEN GALAXY › e zoom brusco |
| 3,5–8 | 02 WALLETS CONNECTED: galáxia do $TOKEN A, 12 carteiras saindo do centro (linha dourada = segura, tracejada = negociou), anel 2 com o que elas também seguram (×N), ficha do token acendendo na batida; clique na carteira #4 (cartão: ALSO IN $TOKEN B · C · D), aviso SAME WALLET · 4 TOP TOKENS; zoom brusco nela |
| 8–11 | queda: abre o $TOKEN B, o C e o D, um por segundo; as carteiras que se repetem deslizam, as novas nascem do centro e a #4 fica sempre no mesmo lugar (anel dourado); contador de carteiras ligadas e segurando |
| 11–12 | a rede dos quatro tokens com a #4 no meio: "IN 4 OF THE TOP TOKENS · A LEAD TO FOLLOW, NOT A BUY SIGNAL" |
| 12–14,5 | NEXORA TOP TOKENS · OPEN. CONNECT. FOLLOW. · rodapé com o aviso |

- `timeline.py` → `tl.json`; `film.html` (cenas; `../common/lib.js` + `../common/short.js`); `music.py` (arranjo; base em
  `../common/short_music.py`): Am · F · C · G, um acorde por token aberto na queda, efeitos só do site, −14 LUFS.
- Render (com `python3 -m http.server 8161` em `out/nexora-cinco`):
  `common/render_short.sh w16-tokens NEXORA-Top-Tokens-14s "NEXORA · Top Tokens"`; conferir com
  `python3 common/verify.py w16-tokens 0.5,2.6,4.6,6.8,8.5,9.5,10.5,11.6,13.6`.
- Legenda do post: `NEXORA-Top-Tokens-14s.X.txt`.
