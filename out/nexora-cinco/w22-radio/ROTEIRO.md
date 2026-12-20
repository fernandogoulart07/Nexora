# NEXORA · Radio / NEXORA FM (15,5 s, 16:9, inglês, com a voz da Mandy)

Curta no estilo do `w16-tokens` (skill `af-120b-short`). Pedido do dono: "Faça um falando sobre a rádio com a Mandy dizendo
que o site é divertido". Mostra a NEXORA FM do site (Fase D9). Estações, frequências (88.1 + 1.1·i), cores, "set" e etiquetas
saem de `scripts/radio_fm.py` (`TH`); as danças da Mandy são os loops do site (`data/fm_loops.json`), extraídos por
`fm_frames.py`. Fala gravada (Brittney, 48 caracteres): "NEXORA is fun! Pick a station and dance with me."

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, NEXORA FM em dourado, LIVE · WITH · MANDY |
| 1–3,5 | o site: o cursor toca na rádio do topo (‹ RADIO · NEXORA FM ›, 1,5), o menu de estações abre (★, BPM, equalizador na que toca), trava em "▶ NEXORA FM · LIVE WITH MANDY" (OPEN NEXORA FM, 2,0), clique (3,0) e zoom brusco |
| 3,5–7,25 | a NEXORA FM: a Mandy grande com o aro de luz, ON AIR e a fala no terço inferior (palavras aparecem quando ela diz; "fun" e "dance" em dourado); o painel entra uma peça por batida: NOW PLAYING (NEXORA FM · THE ORIGINAL · 88.1 MHz · STEREO) 4,5 · visualizador 5,0 · botões WHAT IS IT? / DO YOU LIKE IT? / DANCE! / RANDOM 5,5 · UP NEXT 6,0 · dial com as 19 estações 6,5 |
| 7,25–7,75 | clique em DANCE!: a Mandy começa a dançar, DANCE MODE · ON; o ponteiro sintoniza 95.8 (TUNING…, chiado no visualizador) |
| 7,75–8 | zoom brusco na Mandy + silêncio seco |
| 8–11 | 02 SPIN THE DIAL: uma estação por segundo, cada uma com tema, fundo e dança do site: DEEP HOUSE 95.8 (feixes) · SYNTHWAVE 90.3 (sol e grade, de óculos) · AKU AKU BEAT 105.7 (ondas, máscara); chiado de sintonia em cada troca |
| 11–12 | METAL 104.6 (faixas de perigo); as 19 estações acendem no dial: 19 ORIGINAL STATIONS · GENERATED LIVE IN YOUR BROWSER; chicote |
| 12–15,5 | NEXORA FM · TUNE. CHILL. DANCE. · mini dial · rodapé RADIO › NEXORA FM ON NEXORA · X @nexora_Pons |

- `timeline.py` → `tl.json` (fala em 3,62–7,15, antes do clique em DANCE!); `film.html` (cenas); `music.py`: 120 BPM, Ré maior
  (D · A · Bm · G), uma camada por estação na queda (house, synthwave, marimba e bongôs, power chords), fim em Ré com 7ª e 9ª;
  efeitos só do site; −14 LUFS.
- Quadros das danças (fora do git): `python3 fm_frames.py chill groove house robot aku metal party` (precisa do ffmpeg).
- Legenda embutida: `python3 ../common/short_srt.py .`
- Render (dentro de `out/nexora-cinco`, com o servidor da skill no ar):
  `bash common/render_short.sh w22-radio NEXORA-Radio-15s "NEXORA · Radio"`; conferir com
  `python3 common/verify.py w22-radio 0.5,2.4,4.8,6.8,8.4,9.4,10.4,11.4,13.8`.
- Legenda do post: `NEXORA-Radio-15s.X.txt`.
