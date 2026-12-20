# Vídeos de 20/12/2026

- `NEXORA-Cabals-Arquivo-HOOD-104.mp4`: 59 s, 1080×1920. A Mandy, como detetive, abre o arquivo CABALA-HOOD-104 da NEXORA CABALS, um caso real da pesquisa de 20/12.
- `NEXORA-Atualizacao-20-12.mp4`: 17 s, 1080×1920. Mostra a atualização do site: carteiras escaneadas, carteiras novas no mapa, tokens que passaram no filtro e casos novos na Cabals.
- **Versões em inglês** (pedido do dono, 20/12/2026): `NEXORA-Cabals-Case-File-HOOD-104-EN.mp4` (58 s) e `NEXORA-Update-Dec-20-EN.mp4` (16 s). Mesmas cenas, música e efeitos; narração da Brittney (voz em inglês da Mandy no site, tag `bt1`), textos da tela em inglês e telas regravadas com o site em inglês.

Como foram feitos (fonte em `src/`; os projetos completos ficaram em `/root/shorts/`, fora do repositório):

- **Imagem:** canvas 1080×1920 a 30 qps desenhado por `web/film.js` (longo) e `web/short.js` (curto). O `short.js` usa o motor do `film.js`: o `engine_head.js` é o `film.js` até a linha `// ---------- cenas`. `rend.mjs PASTA "0-99"` grava os quadros com o Playwright.
- **Mandy:** busto 864×604 com transparência, tirado quadro a quadro dos loops do site (`assets/mandy/*`), em `web/mandy/<pose>/NNN.webp`. Não vai para o repositório (47 MB).
- **Telas de verdade:**
  - `capture.mjs URL CASO PASTA desk` grava a NEXORA CABALS: linha do tempo, pistas e as caixas das linhas.
  - `capture_site.mjs URL PASTA` grava o mapa, o radar e a lista de casos.
  - As duas rodam sobre o site local, em português.
- **Dados do caso:** `case_data.py CABALA-HOOD-104 2866`.
  - Os anéis de "mesmo bloco" saem do bloco de cada compra, lido no recibo da transação.
  - As três fichas são as melhores notas desse mesmo bloco.
  - `SKIP_LANES=hacked` tira esse símbolo das trilhas do vídeo.
- **Voz:**
  - `vo.py work/script.json voice.wav work/phrases.json` grava com a Raquel e converte para o timbre da Jessica (`js3`), com o acabamento do `scripts/voice_post.py`.
  - O texto está em `work/script.json`.
- **Som:**
  - Efeitos do próprio site, no volume real: `extract_sfx.py`, `render_sfx.js`, `events.mjs`, `sfx.py`.
  - Música original de detetive, 68 BPM, Ré menor (`musica.py`); no curto, a estação NEXORA FM do site.
  - `SFX_DB=-12 mix.py` deixa a música 6 dB e os efeitos 12 dB abaixo da voz.
  - `finish.sh` normaliza o volume e codifica.

Versões em inglês (fonte em `src/cabals-caso-en/` e `src/nexora-update-en/`):

- Os projetos são cópias dos em português com os textos da tela traduzidos (`web/film.js`, `web/short.js`) e as deixas de cada cena trocadas para as palavras em inglês (`wt('block', /block/)`…). Números no formato inglês (2,866; +$48.0K; 80.8).
- **Voz:** `vo_en.py work/script.json voice.wav work/phrases.json` grava com a Brittney direto (sem conversão) pelo endpoint `with-timestamps` do ElevenLabs, que devolve o tempo de cada letra: as reações da imagem caem na palavra exata. ~1.070 caracteres (os dois vídeos).
- **Telas:** `capture.mjs` e `capture_site.mjs` com `nx_lang = 'en'`.
- O resto (música, efeitos, mix, `finish.sh`) é igual ao português.
