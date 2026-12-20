# NEXORA · Top Wallets (14,5 s, 16:9, inglês, sem voz)

Curta no estilo do `w16-tokens` (skill `af-120b-short`, comando `/af-120b-short`). Pedido do dono: "Top Carteiras".
Carteiras e tokens fictícios (0x91ad…07ce, $TOKEN A…), com o selo ILLUSTRATIVE SIMULATION · FICTIONAL WALLETS. Reais: o
menu 01 TOP WALLETS, as 139 carteiras da Robinhood Chain no mapa e os 30 dias de operações (Fase Y), @nexora_Pons. Mostra
a nota e a posição; nada de peso, fórmula ou critério (Fase V).

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, WALLETS em dourado, SCORE · OPEN · WATCH; atravessa com zoom |
| 1–3,5 | menu do site (01 TOP WALLETS, 02 TOP TOKENS, 03 CABALS, 04 MANDY FOMO, 05 ROADMAP); trava no 01 (OPEN TOP WALLETS), cursor, clique e zoom brusco |
| 3,5–7,75 | 01 SCORED WALLETS · 30 DAYS OF ON-CHAIN TRADES: painel TOP WALLETS (139 WALLETS ON THE MAP · ROBINHOOD CHAIN), colunas iguais às do site (#, WALLET, CLOSED, IN PROFIT, REALIZED, NEXORA SCORE); uma linha por batida, a nota contando; a #1 em dourado; carimbo SCORED; zoom brusco na bolha da #1 |
| 7,75–8 | silêncio seco |
| 8–9 | 02 OPEN ONE: a carteira aberta, anel da nota contando até 84.2, NEXORA SCORE, endereço e #1 · WATCHLIST · NOT APPROVED |
| 9–10 | CLOSED POSITIONS · 30D 18 · 2× OR MORE 6 · REALIZED RESULT +$4.8K, um por meia batida |
| 10–11 | 4 tokens em volta: linha dourada = HOLDS NOW, tracejada = TRADED |
| 11–12 | cartão LIVE · WHAT THIS WALLET IS DOING (BOUGHT $TOKEN A · $420 · 12S AGO) e "WATCH WHAT THEY DO · A LEAD TO FOLLOW, NOT A BUY SIGNAL"; chicote |
| 12–14,5 | NEXORA WALLETS · SCORE. OPEN. WATCH. · rodapé MENU 01 ON NEXORA · X @nexora_Pons e o aviso |

- `timeline.py` → `tl.json`; `film.html` (cenas; `../common/lib.js` + `../common/short.js`); `music.py` (arranjo; base em
  `../common/short_music.py`): 120 BPM, Ré menor, Dm · B♭maj7 · F · Csus, fim em Fá maior com 9ª; riff e tema próprios; um
  acorde por item da queda; efeitos só do site, −14 LUFS.
- Preparar (uma vez por sessão): `bash .claude/skills/af-120b-short/scripts/preparar.sh`.
- Render (dentro de `out/nexora-cinco`, com o servidor da skill no ar):
  `bash common/render_short.sh w20-wallets NEXORA-Top-Wallets-14s "NEXORA · Top Wallets"`; conferir com
  `python3 common/verify.py w20-wallets 0.5,3.3,6.7,8.3,11.3,13.8`.
- Legenda do post: `NEXORA-Top-Wallets-14s.X.txt`.
