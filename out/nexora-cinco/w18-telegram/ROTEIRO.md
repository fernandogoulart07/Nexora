# NEXORA · Telegram (15,5 s, 16:9, inglês, com a voz da Mandy no fim)

Curta no estilo do `w14-buy`. Pedido do dono: "um também onde a pessoa entra no Telegram". Mensagens ilustrativas, celular
como maquete estilizada (selo STYLIZED MOCKUP · ILLUSTRATIVE SIMULATION). O ícone do Telegram é o mesmo desenho do site
(`ICON_TG` em `scripts/token_bar.py`); logos da Pons e da DEX Screener copiadas de `scripts/brand/`.

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, TELEGRAM em azul, COMMUNITY · UPDATES · NEWS |
| 1–3 | o site: NEXORA · AI WALLET INTELLIGENCE e a faixa com os quadrados X · Pons · Telegram · Dex (como no site), menu e mapa de bolhas ao fundo; trava no Telegram (NEXORA ON TELEGRAM), clique e zoom brusco até o azul encher a tela |
| 3–4,8 | 01 JOIN THE COMMUNITY: a página do grupo (NEXORA, t.me/nexoraaipons), JOIN → Joined ✓ (JOINED ✓ grande à esquerda) |
| 5–7,75 | 02 UPDATES FIRST: o chat abre; três avisos da NEXORA (boas-vindas, "Radar update: 39 of 482 tokens passed the filter.", a Mandy no FOMO pelo menu 04) |
| 8–10,5 | 03 TALK WITH THE COMMUNITY: a comunidade conversa (gm, o mapa de bolhas, como abrir uma carteira e a resposta da NEXORA, a página de teste da Cabals), curtidas subindo |
| 10,5–12,25 | 04 ONE TAP AWAY: mensagem com botões Open NEXORA ↗ · Mandy on FOMO ↗ · X @nexora_Pons ↗; toque no Open NEXORA |
| 12,5–15,5 | ícone do Telegram, NEXORA ON TELEGRAM · JOIN. ASK. STAY TUNED.; a Mandy (retrato redondo) diz "Join us on Telegram. See you there." com as palavras acendendo (legenda queimada; também faixa de legenda no arquivo); T.ME/NEXORAAIPONS · X @nexora_Pons e rodapé com os avisos |

- `timeline.py` → `tl.json` (fala em 12,75 s); `film.html` (cenas; `../common/lib.js` + `../common/short.js`); `music.py`
  (arranjo; base em `../common/short_music.py`): F · Am · G · C, efeitos só do site, a música abaixa quando ela fala, −14 LUFS.
- Voz: Brittney (`python3 ../common/short_vo.py w18-telegram "Join us on Telegram. See you there." --tag=a`; escolhida a
  tomada `a`, copiada para `audio/vo.wav` e `vo.json`). Legenda: `python3 common/short_srt.py w18-telegram`.
- Render (com `python3 -m http.server 8161` em `out/nexora-cinco`):
  `common/render_short.sh w18-telegram NEXORA-Telegram-15s "NEXORA · Telegram"`; conferir com
  `python3 common/verify.py w18-telegram 0.5,2.2,3.9,6.8,9.3,11.5,13.4,14.9`.
- Legenda do post: `NEXORA-Telegram-15s.X.txt`.
