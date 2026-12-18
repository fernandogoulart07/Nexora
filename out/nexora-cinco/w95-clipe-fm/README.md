# NEXORA FM · videoclipe 1:1 (inglês), 18/12/2026

Pedido do dono: "quero gerar um vídeo estilo After Effects com a Mandy" → escolheu o **videoclipe da NEXORA FM, 1:1, em inglês**.
Saída: `NEXORA-FM-Clip-1x1-EN.mp4` (1080×1080, 60 qps, ~41 s, −14 LUFS).

## O que tem

| Tempo | Estação | Mandy | Voz (Brittney) |
|---|---|---|---|
| 0:00–0:01 | o monitor liga (swell do site), chiado, o ponteiro vai de 87.5 a 88.1 | aparece como holograma | |
| 0:01–0:04,6 | NEXORA FM (88.1) | sway | "You're tuned in to Nexora FM." |
| 0:04,6–0:07,7 | LO-FI BEATS (89.2) | chill | "Lo-fi beats." |
| 0:07,7–0:12,5 | SYNTHWAVE (90.3) | shades → robot (de óculos) | "Synthwave!" |
| 0:12,5–0:16,4 | DEEP HOUSE (95.8) | house → claps | "Deep house!" |
| 0:16,4–0:20,2 | TECHNO (96.9) | robot2 → robot3 (de óculos) | "Techno!" |
| 0:20,2–0:24,2 | RETRO 8-BIT (102.4) | pump → pump2 | "Retro eight-bit!" (gravada para este vídeo) |
| 0:24,2–0:28,3 | AKU AKU BEAT (105.7) | aku (máscara) | "Aku Aku Beat!" |
| 0:28,3–0:33,1 | METAL (104.6), refrão | metal (chifrinho) | "Metal!" |
| 0:33,1–0:40,4 | NEXORA FM + cartão final (NEXORA FM · 19 ORIGINAL STATIONS · LIVE WITH MANDY · @nexora_Pons) | party → sway | "Nexora FM. Nineteen stations, all original, made live in your browser." |
| 0:40,4–0:41,3 | o monitor desliga (rev do site) | | |

- **Na batida:** cada estação entra no 1º tempo de um compasso dela e dura compassos inteiros; a Mandy troca de dança no
  começo de um compasso, com um "soco" de câmera.
- **Trocas = o sintonizador da NEXORA FM do site** (mesmas contas do `scripts/radio_tuner.js`): a música abafa e some no
  chiado, a próxima entra abafada e abre no 1º tempo. No visual: chiado de TV, glitch em faixas, o ponteiro do dial correndo,
  flash e aberração cromática na Mandy.
- **Estilo After Effects:** nome da estação gigante atrás da Mandy (com o contorno por cima), espectro circular ligado na
  música, anel girando, partículas, luz vazada nas trocas, legendas palavra por palavra, cartão final com texto que se
  decodifica, vinheta, grão e linhas de varredura.
- **Fundos:** cores e motivos de cada estação da NEXORA FM (`TH` do `scripts/radio_fm.py`): nebulosa (NEXORA FM), chuva
  (LO-FI), sol retrô e grade (SYNTHWAVE), feixes (DEEP HOUSE), estrobo e lasers (TECHNO), pixels (8-BIT), ondas (AKU AKU),
  faixas de perigo e tremor (METAL).
- **Som:** só coisas do site: as estações (motor do site), o chiado do sintonizador e os efeitos `swell` e `rev`. Nada
  sintetizado à parte. A música abaixa 4 dB quando a Mandy fala.

## Refazer

```
W=PASTA_DE_TRABALHO
python3 timeline.py                                   # tl.json (estações, compassos, danças, falas)
i=0; for s in "NEXORA FM" "LO-FI BEATS" "SYNTHWAVE" "DEEP HOUSE" "TECHNO" "RETRO 8-BIT" "AKU AKU BEAT" "METAL"; do
  node ../w80-radio/render_station.js "$s" 44 $W/st/$i.f32 41; i=$((i+1)); done
(cd ../w90-radio-fm/video && node render_sfx.js swell rev)
python3 music.py $W/st                                # audio/mix.wav + viz.json
python3 mandy.py $W/mandy                             # camada da Mandy (precisa de opencv-python-headless; ~10 min)
node rec.js preview $W/mandy 2.5,9,13                 # prev/*.jpg
node rec.js video $W/mandy $W/p0.mp4 0 10.32          # em partes, em paralelo (de/até em segundos)
./mux.sh NEXORA-FM-Clip-1x1-EN.mp4 $W/p0.mp4 …
```
