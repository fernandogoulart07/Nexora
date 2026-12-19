# NEXORA Cabals · test version (15,5 s, 16:9, inglês)

Curta no mesmo estilo do `w14-buy` (cortes rápidos na grade de 120 BPM, efeitos de After Effects, trilha original, efeitos
do site). Dados simulados (selo ILLUSTRATIVE SIMULATION). Pedido do dono: um curta para a Cabals "deixando bem claro no final
que é um teste, até mesmo falando".

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, CABALS em dourado, CASES · CLUES · VERDICT; zoom atravessa |
| 1–3,5 | CASE FILES: busca "synchronized entry · robinhood", varredura, 7 casos (Robinhood, Base, Elysium); trava dourada no CABALA-HOOD-007 (fichas SUSPICION 87/99, WALLETS 6, TOKENS 3); clique e zoom brusco |
| 3,5–4,5 | quadro de detetive: o caso no centro, 6 carteiras ligadas por fios vermelhos, fios dourados = mesma origem |
| 4,5–8 | 02 FOLLOW THE CLUES: linha do tempo com 3 tokens (as 6 carteiras na mesma janela), 6 pistas marcadas na batida, veredito SUSPECT (carimbo), aviso NEVER ON THE MAIN LIST; zoom brusco |
| 8–13 | a Mandy (pose "apresentando") ao lado do cartão NEXORA CABALS · BETA · TEST VERSION; fala "Heads up: NEXORA Cabals is still a test. We're improving it every day." com legenda palavra por palavra; carimbo TEST no "test." |
| 13–15,5 | NEXORA CABALS · CASES. CLUES. · carimbo TEST VERSION · rodapé com BETA, "a group is a lead, not proof" e o aviso de simulação |

- Voz: Brittney (ElevenLabs), `python3 ../common/short_vo.py . "texto" --tag=a` → take `a` (`audio/vo_a.mp3`, guardado); `vo.wav` = `ffmpeg -i audio/vo_a.mp3 -ar 48000 -ac 1 audio/vo.wav` e `vo.json` = cópia de `vo_a.json`.
- `timeline.py` → `tl.json` (tempos, impactos, efeitos do site, palavras da fala).
- `film.html` (cenas; usa `../common/lib.js` e `../common/short.js`).
- `music.py` (arranjo; instrumentos e acabamento em `../common/short_music.py`) → `audio/mix.wav`: Lá menor harmônico,
  Am · F · Dm · E, a música abaixa com a fala como no site (0,55 → 0,2), efeitos só do site, −14 LUFS, pico ≤ −1 dBTP.
- `python3 ../common/short_srt.py .` → `audio/subs.srt` (faixa de legenda separada; a fala também está gravada na imagem).
- Render (com `python3 -m http.server 8161` em `out/nexora-cinco`):
  `common/render_short.sh w15-cabals NEXORA-Cabals-Test-15s "NEXORA Cabals · test version"`; conferir com
  `python3 common/verify.py w15-cabals 0.5,2.6,4.2,6.6,9.0,10.7,12.2,14.6`.
- Legenda do post: `NEXORA-Cabals-Test-15s.X.txt`.
