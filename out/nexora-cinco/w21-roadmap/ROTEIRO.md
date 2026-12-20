# NEXORA · Roadmap (14,5 s, 16:9, inglês, sem voz)

Curta no estilo do `w16-tokens` (skill `af-120b-short`). Pedido do dono: "Pegue o road map e faça um vídeo". Mostra o
ROADMAP do site (Fase U: a visita guiada com a Mandy). Capítulos, botões, perguntas e respostas são os de
`scripts/roadmap_lines.py` (as respostas encurtadas). Carteiras fictícias, com o selo ILLUSTRATIVE SIMULATION · FICTIONAL
WALLETS. As falas aparecem escritas (sem gravação nova).

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, ROADMAP em dourado, A GUIDED TOUR WITH MANDY |
| 1–3,5 | menu do site; trava no 05 ROADMAP (OPEN THE ROADMAP), cursor, clique e zoom brusco |
| 3,5–4 | HUD do site: LOADING MODULE · OPENING THE ROADMAP, barra até 100% |
| 4–6,5 | 01 MEET YOUR GUIDE: tela do Roadmap; os 8 capítulos entram um a cada meia batida (CABALS com IN TESTING); retrato da Mandy e o balão "Hey, I'm Mandy. Take a walk with me around NEXORA." acendendo; START THE TOUR · CHOOSE A QUESTION · SKIP THE INTRO; clique em CHOOSE A QUESTION |
| 6,5–7,75 | "Tap a question and I'll take you to the answer."; 3 perguntas entram na batida; clique em "Where do I see a wallet's score?" (o capítulo 02 MAP acende); zoom brusco na pergunta |
| 7,75–8 | silêncio seco |
| 8–11 | 02 ON THE SCREEN: painel do Roadmap à esquerda (pergunta do visitante, resposta acendendo, botão da ação) e a página de verdade à direita; o resto escurece e a parte acende em dourado: 8 a coluna NEXORA SCORE · 9 a esfera #1 com a ficha aberta · 10 o rádio do topo com o menu de estações (▶ NEXORA FM · LIVE WITH MANDY) |
| 11–12 | a página acende inteira; 8 CHAPTERS · 36 READY QUESTIONS; "ASK A QUESTION · SEE THE ANSWER ON THE SCREEN"; chicote |
| 12–14,5 | NEXORA ROADMAP · ASK. SEE. EXPLORE. · rodapé MENU 05 ON NEXORA · X @nexora_Pons e o aviso |

- `timeline.py` → `tl.json`; `film.html` (cenas; `../common/lib.js` + `../common/short.js`); `music.py` (arranjo; base em
  `../common/short_music.py`): 120 BPM, Fá lídio (Fmaj7 · G/F · Em · Am7), fim em Fá maior com 7ª e 11ª aumentada; um sino
  por capítulo e por pergunta; efeitos só do site, −14 LUFS.
- Preparar (uma vez por sessão): `bash .claude/skills/af-120b-short/scripts/preparar.sh` (o retrato usa os quadros da Mandy).
- Render (dentro de `out/nexora-cinco`, com o servidor da skill no ar):
  `bash common/render_short.sh w21-roadmap NEXORA-Roadmap-14s "NEXORA · Roadmap"`; conferir com
  `python3 common/verify.py w21-roadmap 0.5,3.3,4.9,6.9,8.6,9.7,10.8,11.4,13.8`.
- Legenda do post: `NEXORA-Roadmap-14s.X.txt`.
