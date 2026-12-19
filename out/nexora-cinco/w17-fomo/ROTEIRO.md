# NEXORA · Mandy on FOMO (15,5 s, 16:9, inglês, com a voz da Mandy)

Curta no estilo do `w14-buy`. Pedido do dono: "a pessoa entrando no site, entrando no FOMO, vendo os sinais da Mandy, cria
sinais fictícios, e a pessoa comprando pelo FOMO e acompanhando os sinais na comunidade". Sinais e tokens fictícios
($TOKEN A…), celular como maquete estilizada (selo STYLIZED MOCKUP · ILLUSTRATIVE SIMULATION). Símbolo e nome "fomo" oficiais
(`fomo_symbol.png`, `fomo_wordmark.svg`, cópias de `scripts/brand/`). Sem link de indicação (ver a nota da legenda).

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, MANDY ON FOMO em lilás, SIGNALS · BUY · COMMUNITY |
| 1–3 | o site: menu (01 TOP WALLETS … 05 ROADMAP) e o mapa de bolhas ao fundo; trava no 04 MANDY FOMO (SIGNALS FROM MANDY), clique e zoom brusco |
| 3–5,75 | o cartão MANDY ON FOMO do site: retrato redondo animado (loop "apresentando"), anel pulsando e barras quando ela fala; o balão acende palavra por palavra com a voz: "My signals go out on FOMO. Come in and follow me." (legenda queimada; também faixa de legenda no arquivo); botão grande com a logo do FOMO e ENTER ↗ brilhando; clique |
| 6–7,75 | 02 MANDY'S SIGNALS: o celular entra; perfil da Mandy, Follow → Following ✓; três sinais (NEW LAUNCH, STRONG VOLUME, AT SUPPORT; "N scored wallets in · filter passed ✓"); toque no $TOKEN A |
| 8–10,5 | 03 BUY ON FOMO: o sinal com gráfico, carteiras, filtro, liquidez e FDV; Buy → folha com 0.01 / 0.05 / 0.1 ETH → Confirm → Buying… → Bought on FOMO (BOUGHT ✓ grande à esquerda) |
| 10,5–12,75 | 04 FOLLOW THE COMMUNITY: aba Community com comentários e o aviso fixado da Mandy ("Liquidity holding, dev never sold. Not financial advice."), contador "+86 following this signal" |
| 13–15,5 | símbolo do FOMO, NEXORA MANDY ON FOMO · SIGNALS. BUY. FOLLOW. · MENU 04 ON NEXORA · X @nexora_Pons · rodapé com os avisos |

- `timeline.py` → `tl.json` (fala em 3,15 s, termina antes do clique em ENTER); `film.html` (cenas; `../common/lib.js` +
  `../common/short.js`); `music.py` (arranjo; base em `../common/short_music.py`): C · G · Am · F, o riff sai enquanto ela
  fala e a música abaixa como no site, efeitos só do site, −14 LUFS.
- Voz: Brittney (`python3 ../common/short_vo.py w17-fomo "My signals go out on FOMO. Come in and follow me." --tag=a`;
  escolhida a tomada `a`, copiada para `audio/vo.wav` e `vo.json`). Legenda: `python3 common/short_srt.py w17-fomo`.
- Render (com `python3 -m http.server 8161` em `out/nexora-cinco`):
  `common/render_short.sh w17-fomo NEXORA-Mandy-on-FOMO-15s "NEXORA · Mandy on FOMO"`; conferir com
  `python3 common/verify.py w17-fomo 0.5,2.2,4.6,6.8,9.15,10.2,11.6,14.6`.
- Legenda do post: `NEXORA-Mandy-on-FOMO-15s.X.txt`.
