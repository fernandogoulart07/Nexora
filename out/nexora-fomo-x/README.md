# NEXORA × FOMO: anúncio de 16 s para o X (13/12/2026)

**"O token que ninguém estava olhando"**: cenário simulado com o token fictício **DEMO-01**.

- `NEXORA-FOMO-16s.mp4`: 1920×1080, 30 qps (480 quadros, 16,0 s), H.264 High yuv420p, AAC 48 kHz 256 kbps, faststart.
  Áudio em −15 LUFS, pico −2,9 dBFS.
- `NEXORA-FOMO-16s.srt`: legendas em inglês no tempo da fala (as do vídeo já vêm gravadas na imagem; ao subir o SRT
  no X elas aparecem em dobro, então use o SRT só onde as legendas gravadas não servirem).
- `qa/`: folha de contato, quadros dos cortes e os quadros reduzidos a 390 px de largura (tela de celular). O selo, os
  horários de entrada e o score continuam legíveis.

## Roteiro

| Tempo | Imagem | Fala (Brittney) |
|---|---|---|
| 0–3 s | Terminal da Mandy → mapa de bolhas → "Top token?": as 3 carteiras acendem em amarelo, uma de cada vez, e ligam no DEMO-01. Título "3 wallets. 1 token." | "Three top-ranked wallets found the same token." |
| 3–7 s | Página do token: close na tabela (96.0 EARLY −2.8D · 95.3 STANDARD −2.5D · 93.8 STANDARD −2.3D), sobe pela linha da carteira e entra no token, que vira um ponto dourado | "Nexora showed me who got in, and when." |
| 7–10,9 s | Corte pelo ponto dourado para um gráfico **ilustrativo**: as entradas antes do sinal, o mercado sobe a +38%, recua a +14% e fecha a +22,5%. Fluxo de ordens e comunidade, os dois marcados SIMULATED | "Then the market woke up." |
| 10,9–16 s | Clique em "04 MANDY FOMO" → cartão "Mandy on FOMO" + ficha ilustrativa ENTRY $0.0142 → EXIT $0.0174 → RESULT +22.5% → "Research on Nexora. Results on FOMO." + "MANDY ON FOMO · COMING SOON" | "I'll use Nexora to find the trades. On FOMO, you can see how they turn out." |

- "SIMULATED SCENARIO" fica no canto desde o 1º quadro. Não aparece token real, botão de compra, promessa de retorno nem
  contagem regressiva. Nenhum número de perfil do FOMO (o perfil ainda não existe: `FOMO_URL = None`, daí o "COMING SOON").
- Mandy: loops originais (`point` espelhado até 10,9 s, depois `idle`), à direita e atrás da interface.
- Som: efeitos do site no volume real (`metal` nos cliques, `swoosh`, 3× `wallet`, `pulse` no corte dourado, `blip` em cada
  ordem, `rev` levando ao corte, `swell` no final). Música = estação DEEP HOUSE do site: abafada no começo, abre no corte
  dourado, cresce na subida e corta seco em 10,867 s, então a última fala sai limpa.

## Como foi feito (para refazer)

Tudo rodou numa pasta de rascunho com esta estrutura: `site/` (cópia do repositório), `takes/`, `audio/`, `mandy/`,
`out/`. Os scripts em `tools/` usam esses caminhos relativos. **O site do repositório não foi alterado.**

1. **Cópia com dados de demonstração:** copiar o repositório para `site/`, apagar lá os dados de cabalas/reserva,
   `python3 tools/demo_data.py site/data` (50 carteiras e 24 tokens fictícios DEMO-xx, DEMO-01 em 1º com score 85.3) e
   `NEXORA_OFF=trade,cabalas python3 -I scripts/build_site.py scripts/base_index.html index.html` dentro de `site/`
   (sem os botões de negociar). Depois trocar no `index.html` da cópia "SNAPSHOT DATA" por "DEMO DATA" e
   "SNAPSHOT · NOT A FOMO POST" por "DEMO DATA · NOT A FOMO POST", e os 3 textos que dizem que os dados são reais da
   Robinhood por um aviso de demonstração fictícia. Servir com `python3 -m http.server 8191`.
2. **Gravar o site real quadro a quadro:** `node tools/rec.js A|B|C` (relógio virtual `vclock.js`; câmera = recorte do
   `Page.captureScreenshot` com escala, então o texto fica nítido em qualquer zoom). A = terminal/mapa, B = página do
   token, C = menu e cartão do FOMO. No B, a página é desenhada 40 vezes antes do quadro 0, senão a tabela entra atrasada.
3. **Mandy:** `python3 tools/mandy_frames.py` (quadros RGBA dos loops `assets/mandy/*-full`).
4. **Voz:** `python3 tools/vo.py` (ElevenLabs, voz Brittney, `eleven_multilingual_v2`, com marcação de tempo por palavra).
5. **Efeitos e música do site:** `python3 tools/extract_sfx.py` + `node tools/render_sfx.js`, `node tools/music_render.js 40 audio/deephouse.f32`.
6. **Composição:** servir a pasta de rascunho na porta 8192 e `node tools/compose.js video` (`stage.html` + `stage.js`
   desenham cada quadro num canvas; `node tools/compose.js stills 0,90,…` gera quadros soltos para conferir).
7. **Mixagem:** `python3 tools/mix.py` (grava `bed.wav`, `voice.wav` e o SRT) → compressor na voz e soma no ffmpeg →
   ganho até −15 LUFS → junta com o vídeo (`-c:v copy -c:a aac -b:a 256k -movflags +faststart`).

## Observações

- No take do menu (10,9–11,3 s) aparece atrás do menu a silhueta preta da Mandy do site: é o estado "desligada" real
  ("CLICK TO TALK").
- A linha horizontal que cruza o mapa em ~1 s é a varredura do próprio mapa do terminal ao trocar de vista.
