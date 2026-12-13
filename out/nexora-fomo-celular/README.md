# Vídeo: a Mandy mostra o FOMO no celular (19 s, para o X)

`NEXORA-Mandy-FOMO-celular-19s.mp4`: 1920×1080, 30 qps, H.264 + AAC 256k, −15 LUFS. Legendas em
`NEXORA-Mandy-FOMO-celular-19s.srt` (as legendas também estão gravadas na imagem, para quem vê sem som).

## O que aparece

| Tempo | Celular | Mandy (voz Brittney) | Título à esquerda |
|---|---|---|---|
| 0–3 s | página **real** fomo.family (topo → FEED) | "This is FOMO, where traders follow traders." | Traders follow traders. |
| 3–6 s | ALERTS: "real time notifications for what the best are buying" | "You see what the best are buying, in real time." | See what the best are buying. |
| 6–9 s | "a trading app for the rest of us · join 4,000,000+ users" | "Over four million people already trade here." | 4,000,000+ (fonte: fomo.family) |
| 9–12 s | troca para o cartão **real** "MANDY ON FOMO" da NEXORA; destaque nos sinais | "Soon, I'll post my Nexora signals on FOMO." | NEXORA signals, posted on FOMO. |
| 12–16 s | destaque em "MANDY ON FOMO · COMING SOON" | "Follow along, and see every trade: wins and losses." | Every trade. Wins and losses. |
| 16–19 s | cartão final | — | Signals from NEXORA. Trades on @fomo. · MANDY ON FOMO · COMING SOON |

- A página do FOMO foi gravada do site deles (https://fomo.family) num iPhone 13 simulado, quadro a quadro.
  Nada foi inventado: a "prova social" é o número que o próprio FOMO publica ("join 4,000,000+ users").
- O cartão da NEXORA é o do site real (dados do snapshot, sem os botões de TRADE), numa cópia local; o site não foi alterado.
- O perfil da Mandy no FOMO **ainda não existe** (`FOMO_URL` vazio em `scripts/fomo.py`), por isso o vídeo diz "soon" e
  "COMING SOON". Nenhum seguidor, trade ou número de perfil foi inventado.
- A Mandy é o loop original `point` (apontando), espelhado. Ela não "pega" o celular: o celular sobe na frente dela.
  Para ela pegar o celular de verdade, é preciso uma animação nova (ver o prompt na conversa de 13/12/2026).
- Efeitos: só os do site, no volume real (`swoosh`, `tick`, `metal`, `token`, `wallet`, `swell`, `chime`). Música: a
  estação DEEP HOUSE da rádio do site, mais baixa sob a voz.

## Como refazer (pasta de trabalho fora do repositório)

Pasta de trabalho com `fomo/` e `x/` (o `x/` é a do vídeo `out/nexora-fomo-x/`: loops da Mandy em `x/mandy/point/`,
estação e efeitos em `x/audio/`).

1. Cópia do site sem TRADE: copiar o repositório para `fomo/site/` e rodar
   `NEXORA_OFF=trade python3 -I scripts/build_site.py scripts/base_index.html index.html`; servir com
   `python3 -m http.server 8193 --bind 127.0.0.1` dentro de `fomo/site/`.
2. Gravações (precisam de `vclock.js` do `out/nexora-fomo-x/tools/` ao lado):
   - `node rec_fomo.js` → `screen_fomo/` (fomo.family pelo proxy, rolagem pelos pontos `K`);
   - `node rec_nx.js full 9.4` → `screen_nx/` (cartão `#fomo`).
   - `node probe_nx.js` mostra a posição de cada texto do cartão (usada nos destaques).
3. Voz: `python3 tools/vo.py` (a fala 4 saiu certa com `--seed=23 --tag=s23`; as outras sementes diziam "next" no
   lugar de "Nexora"). Conferir a pronúncia com o Scribe (speech-to-text) da ElevenLabs.
4. Servir a pasta de trabalho na porta 8194 e compor: `node tools/compose.js stills 0,90,300` (prévias) ou
   `node tools/compose.js video out/video_noaudio.mp4`.
5. Som: `python3 tools/mix.py` → `out/bed.wav`, `out/voice.wav`, `out/captions.srt`; depois
   - `ffmpeg -i voice.wav -i bed.wav -filter_complex "[0:a]acompressor=threshold=0.1:ratio=3:attack=4:release=90:makeup=1.6:knee=4[v];[v][1:a]amix=inputs=2:normalize=0[m]" -map "[m]" mix_raw.wav`
   - medir (`ebur128`) e ajustar o `volume` para −15 LUFS:
     `ffmpeg -i mix_raw.wav -af "volume=1.9dB,aresample=192000,alimiter=limit=0.84:attack=2:release=40:level=0:asc=1,aresample=48000" mix_final.wav`
   - juntar: `ffmpeg -i video_noaudio.mp4 -i mix_final.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart final.mp4`

## Quando o perfil da Mandy no FOMO existir

Gravar a página **do perfil dela** (no lugar do cartão "COMING SOON") e trocar "soon"/"COMING SOON" pela @ dela.
Também pôr `FOMO_URL` e `FOMO_HANDLE` em `scripts/fomo.py` e rodar o build do site.
