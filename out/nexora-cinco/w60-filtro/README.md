# Vídeo: o filtro da NEXORA (482 tokens → 39)

A Mandy conta como o filtro da rodada de 19/12/2026 deixou 39 de 482 tokens e mostra, no terminal dela, a varredura das
carteiras (1.122 analisadas, 139 no mapa) e as três etapas do filtro dos tokens (mercado, contrato e robôs, dev que nunca
vendeu), terminando no mapa RADAR de verdade. Só categorias que o site já mostra; nenhum corte, peso ou fórmula (o método
é segredo da NEXORA). "Não é sinal de compra" na fala final e no cartão.

- `NEXORA-Filtro-Mandy.mp4` (português, Jessica) + `NEXORA-Filtro-Mandy.pt.srt`
- `NEXORA-Filter-Mandy.mp4` (inglês, Brittney) + `NEXORA-Filter-Mandy.en.srt`

Gravado do site real (o `index.html` da raiz) quadro a quadro com relógio virtual. A camada do filtro (`filtro.js`) é desenhada
por cima do mapa do terminal e termina nas bolhas reais do RADAR. Música: a estação TECHNO do site, renderizada com o motor
do site. Efeitos: só os do site, no volume real.

## Passo a passo (`NXLANG=pt` ou `en`)

1. Quadros da Mandy (uma vez; `out/nexora-cinco/mandy/`, fora do git): `mandy_extract.py` do `out/nexora-mandy-film`, com as
   pastas apontando para a raiz do repositório, para as poses `idle`, `listening` e `wave`.
2. Dados: `python3 prep.py` → `filtro_data.json` (lê `data/nexora_token_radar.json`; as 1.122 carteiras analisadas são o universo de 18/12, fixo no script).
3. Voz: `NXLANG=pt python3 ../common/vo.py . --speed=0.92 --tag=pt` (inglês: `--speed=0.95 --tag=en`); conferir com
   `python3 ../common/vo_check.py . vo1_pt vo2_pt …`.
4. Linha do tempo: `NXLANG=pt python3 timeline.py` → `tl_pt.json`, legendas `.srt` e `audio/vo_track.wav`.
5. Efeitos e música: `python3 extract_sfx.py && node render_sfx.js tick blip swell chime rev swoosh pulse metal wallet token`;
   `node ../w80-radio/render_station.js "TECHNO" 66.6 audio/techno.f32 62.59`.
6. Mixagem: `NXLANG=pt python3 mix.py` → `audio/mix_pt.wav` (−14 LUFS, pico ≤ −1 dBTP). Rodar logo depois do passo 4 do
   mesmo idioma (o `audio/vo_track.wav` é do último idioma montado).
7. Imagem: servidor na raiz (`python3 -m http.server 8177 --bind 127.0.0.1`), `NXLANG=pt node rec.js video parts/pt.mp4`
   (~16 min; `node rec.js preview 3.2,31.5` grava só alguns quadros em `prev/`).
8. Junta: `NXLANG=pt ./mux.sh NEXORA-Filtro-Mandy.mp4 parts/pt.mp4`.

Só na gravação: o `rec.js` troca a saudação automática do terminal pela 1ª fala, desliga as perguntas automáticas ao trocar de
aba e expõe o terminal (`window.NXH`). O site publicado não muda.
