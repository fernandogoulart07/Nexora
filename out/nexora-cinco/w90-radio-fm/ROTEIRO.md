# NEXORA RADIO FM: vídeo da Mandy com as rádios (roteiro e animações para gerar)

Ideia do dono (11/12/2026): um vídeo todo personalizado. Tela preta estilo terminal, a Mandy **bem grande, do torso para
cima** (ela é o destaque), o rádio NEXORA FM ao lado. Ela diz oi, apresenta a NEXORA como uma experiência além do
convencional e vai trocando as estações: olha para o rádio, toca, fala o nome, e a música entra **bem alta** enquanto ela
dança e curte cada estilo. As animações da Mandy o dono gera no ChatGPT ou no Grok; o resto (rádio, música, voz, efeitos,
legendas) é montado aqui.

Storyboard: `storyboard/NEXORA-Radio-FM-storyboard.jpg` (todos os quadros) e `storyboard/frames/NN.jpg` (cada quadro em 1920×1080).
As poses do storyboard são imagens do site, só como referência; no vídeo entram as animações geradas, no mesmo enquadramento.
Refazer o storyboard: `python3 storyboard/crop.py`, `node storyboard/render.js` e `node storyboard/render_sheet.js`.

## Versão atual (11/12/2026): programa de rádio no terminal NEXORA FM

Pedido do dono: um **terminal de rádio feito do zero, só para o vídeo** (não é o site). A Mandy é a locutora, como numa FM:
apresenta a rádio, conversa com quem está ouvindo ("conexão ambiente, para curtir as músicas enquanto você trabalha"),
chama as músicas e fala um pouco entre elas. O terminal começa com a **estética do site** (azul cobalto #4f6dff, creme
#ffd8ac, fundo #030409) e **cada estação troca a paleta**. Por enquanto só demonstrações, sem vídeo.

Conceito: `terminal/NEXORA-FM-terminal-conceito.jpg` (folha) e `terminal/frames/NN.jpg` (cada cena em 1920×1080).
Refazer: `node terminal/render.js` e `node terminal/render_sheet.js` (cenas e cores em `terminal/scenes.js`, desenho em `terminal/radio.html`).

**O terminal:**
- Barra de cima: logo NEXORA **FM**, "AMBIENT CONNECTION · MUSIC TO WORK TO", luz **ON AIR** (acesa quando a Mandy está
  com o microfone aberto; com só música vira "MUSIC") e relógio.
- Mandy à esquerda, grande, do torso para cima. Quando ela fala, aparece o **terço inferior** de TV/rádio: "● MIC LIVE · MANDY · HOST",
  medidor do microfone e a fala. Com só música, o selo "AUTO DJ · ESTAÇÃO · ENJOY THE MUSIC".
- À direita: **NOW PLAYING** (estação, nome do set, BPM, etiquetas de clima, disco girando com o selo da NEXORA),
  **visualizador** (espectro + linha de onda; sol retrô no synthwave, distorção no metal; mostra "MUSIC −8 dB" quando ela
  fala e "VOL MAX" quando é só música), **UP NEXT** (fila) e **WORK MODE** (sessão de foco com contador, "keep it on while you work").
- Embaixo: **dial FM** com as 19 estações; o ponteiro anda até a estação atual e as já tocadas ficam acesas.
- Paletas: LO-FI = como o site · SYNTHWAVE magenta e ciano (sol e grade neon) · DEEP HOUSE ciano (feixes de luz) ·
  AKU AKU BEAT verde e amarelo (ondas) · METAL vermelho (faixas de perigo, tela tremendo) · NEXORA FM = volta ao azul do site.
- Nomes dos sets (inventados, músicas originais): Slow Research, Late Night Charts, Wallets in Motion, Island Break,
  Vertical Candle, The Original.

**Roteiro do programa (~61 s; blocos de música de 6 s, pedido do dono em 11/12; TECHNO entrou com o clipe g05):** cada estação toca 6 s e a animação
dela é cortada e acelerada/desacelerada para durar exatamente isso (ver "Encaixe das animações" abaixo). As falas curtas
entram por cima do começo de cada bloco, como um locutor.

| Tempo | Bloco | No ar | Fala (EN) | PT |
|---|---|---|---|---|
| 0:00–0:04 | Vinheta | sopro + "NEXORA FM" sussurrado, o terminal liga | — | — |
| 0:04–0:11 | Abertura | LO-FI baixinho, ON AIR | Hey, you're tuned in to NEXORA FM. I'm Mandy, and I'll keep you company while you work. | Oi, você está ouvindo a NEXORA FM. Eu sou a Mandy, e vou te fazer companhia enquanto você trabalha. |
| 0:11–0:17 | Conexão ambiente | LO-FI baixinho, ON AIR | This is an ambient connection: no ads, no noise. Just original music, made live in your browser. | Isso aqui é uma conexão ambiente: sem anúncios, sem barulho. Só música original, criada ao vivo no seu navegador. |
| 0:17–0:23 | LO-FI | a música sobe, AUTO DJ | Let's start slow. Lo-fi, for deep focus. | Vamos começar devagar. Lo-fi, para focar de verdade. |
| 0:23–0:29 | SYNTHWAVE | troca com estática (azul → magenta), música alta | Still with me? Let's light up the night. Synthwave. | Ainda comigo? Bora acender a noite. Synthwave. |
| 0:29–0:35 | DEEP HOUSE | fala por cima da introdução | Feel that groove? Deep house, for when the wallets start moving. | Sentiu esse groove? Deep house, para quando as carteiras começam a se mexer. |
| 0:35–0:41 | TECHNO | música alta, estrobo nas bordas | Faster now. Techno! | Mais rápido agora. Techno! |
| 0:41–0:47 | AKU AKU BEAT | música alta | Quick island break. Aku Aku Beat! | Pausa rápida na ilha. Aku Aku Beat! |
| 0:47–0:53 | METAL | música alta | Okay, coffee's kicking in. Let's go heavy. Metal! | Pronto, o café bateu. Agora é pesado. Metal! |
| 0:53–1:01 | Encerramento | NEXORA FM, as 19 estações na tela | That was NEXORA FM. Nineteen original stations. Keep it on while you work. I'll be right here. | Essa foi a NEXORA FM. Dezenove estações originais. Deixa tocando enquanto você trabalha. Eu fico aqui. |

Entre os blocos dá para pôr "vinhetas" de FM (a voz dela dizendo "NEXORA FM" com eco e um sopro), como nas rádios.

**Animações desta versão** (mesmas regras e prompt base de baixo): `01_oi`, `02_fala`, `03_olha_radio`, `04_troca`,
`05_lofi`, `06_synthwave`, `07_house`, `10_aku`, `09_metal`, `14_tchau` e uma nova:

| Arquivo | Ação |
|---|---|
| `15_locutora` | She talks warmly and calmly to the camera like a late-night radio host, leaning slightly toward the camera, relaxed smile, small hand gestures. |

`08_techno`, `11_orquestra`, `12_ny` e `13_nexora` ficam opcionais (para uma versão mais longa).
Ideia opcional: fones de ouvido grandes no pescoço dela ("wearing large over-ear headphones around her neck"), para
reforçar a rádio; só vale se todas as animações vierem com os fones.

## Vídeo v1 (12/12/2026): `video/NEXORA-Radio-FM-v1.mp4` (46,5 s, 1920×1080, 60 qps)

Pedido do dono: "assim que finalizar as animações, faça o vídeo apresentando a rádio; os efeitos sonoros estão ficando
muito exagerados, use os efeitos sonoros reais do site". Feito com as 5 animações recebidas (g01–g05).

| Tempo | Estação | Mandy | No ar |
|---|---|---|---|
| 0:00–0:03,5 | NEXORA FM (vinheta) | g01 quase parada | o terminal liga; "You're tuned in to Nexora FM." |
| 0:03,5–0:09,5 | LO-FI BEATS | g01 curtindo | "Lo-fi beats." na troca |
| 0:09,5–0:15,5 | SYNTHWAVE | g01 dançando | "Synthwave!" |
| 0:15,5–0:21,5 | DEEP HOUSE | g04 | "Deep house!" |
| 0:21,5–0:27,5 | TECHNO | g05 | "Techno!" |
| 0:27,5–0:33,5 | AKU AKU BEAT | g03 (máscara) | "Aku Aku Beat!" |
| 0:33,5–0:39,5 | METAL | g02 (chifrinho) | "Metal!" |
| 0:39,5–0:46,5 | NEXORA FM | g01 em câmera lenta | "Nexora FM. Nineteen stations, all original, made live in your browser." e o terminal desliga |

- **Som, tudo do site:** as estações são o motor da rádio do site renderizado fora do navegador
  (`../w80-radio/render_station.js`), e as trocas seguem o `nxRSet`: no clique o volume cai (constante de 0,12 s), 380 ms
  depois a estação nova recomeça do início (1ª nota 0,46 s depois do clique, no começo do bloco) e o volume sobe
  (constante de 0,6 s). Quando a Mandy fala, a música abaixa como no site (0,55 → 0,2, −8,8 dB, constante de 0,25 s).
- **Efeitos: só os reais do site, no volume real.** `video/extract_sfx.py` copia o objeto de efeitos do `index.html`
  (`video/site_sfx.js`) e `video/render_sfx.js` toca cada um na mesma cadeia do site (master 0,85 → compressor). Entram
  nos mesmos momentos do site: `swell` ao ligar, `tick` ao passar no botão da estação (quase inaudível, como no site),
  `blip` quando a resposta com voz começa, `rev` ao fechar. Nenhum efeito sintetizado (os do vídeo anterior saíram).
- Voz: Brittney (ElevenLabs), como locutora: o nome da estação cobre a sintonia e termina quando a estação nova entra.
  Mixagem: −14 LUFS, pico ≤ −1,9 dBFS; a voz fica 5 a 9 dB acima da música abaixada.
- Terminal: `video/fm.html` (versão animada do `terminal/radio.html`): cores trocam na sintonia, visualizador com o
  espectro da música mixada (`viz.json`), ON AIR e terço inferior com as palavras no tempo da gravação, dial andando,
  fila, sessão de foco correndo, motivos por estação (sol do synthwave, feixes do house, estrobo do techno no tempo,
  ondas do aku, faixas de perigo do metal), liga e desliga como um monitor de tubo e cartão NEXORA FM no fim.
- Refazer: `python3 video/timeline.py` → `node ../w80-radio/render_station.js …` (comandos no `music.py`) →
  `python3 video/music.py` → `python3 clips/montar.py clips/edl_video.json SAIDA --work PASTA --rgba-seq PASTA_MANDY` →
  `node video/rec.js video PASTA_MANDY parte.mp4 DE ATÉ` → `video/mux.sh SAIDA.mp4 partes…`. Legendas: `video/srt.py`.
- **Quando chegarem as animações em que ela fala** (abertura, locutora, tchau) e a de trocar a estação, elas entram na
  vinheta e no encerramento (hoje o fim é o g01 em câmera lenta) e a voz pode ficar sincronizada com a boca.

## Animações recebidas (o dono manda aos poucos)

Ficam em `clips/`. Teste de cada uma no terminal: `python3 terminal/clip_prep.py clips/ARQUIVO.mp4 PASTA 1.65 QUADROS…`
(tira o fundo com IA e imprime `ml mt mh`) e depois `node terminal/render_clip.js PASTA ml mt mh cena:quadro…`.

| Clipe | Como veio | O que tem | Onde entra |
|---|---|---|---|
| `g01_fones_curtindo_dancando.mp4` (11/12) | 12 s, 784×1168, 24 qps, sem som, corpo inteiro, fundo azul-marinho escuro, câmera parada, **com fones** | 0–5 s: parada, olha para baixo sorrindo e depois para a câmera; 6–12 s: dança (balanço, passo para o lado); aos 9 s olha para a direita (para o rádio) | LO-FI (0–5 s), SYNTHWAVE (dança), olhar para o rádio (9 s). Teste: `terminal/clip_test/` |
| `g02_metal_original.mp4` (11/12) | 12 s, 784×1168, 24 qps, **com som**, fundo azul-marinho, com fones; a câmera aproxima entre 4 e 6 s (corpo inteiro → cintura para cima) | parada, faz o chifrinho do rock com a mão e bate cabeça sorrindo (a partir de ~6 s) | METAL. Pedido do dono: sem som e mais fluida → `g02_metal_60fps_sem_som.mp4` |
| `g03_aku_original.mp4` (11/12) | 12 s, 784×1168, 24 qps, com som, fundo azul-marinho, com fones, câmera parada | segura uma máscara de madeira no peito, cobre o rosto com ela e pula no ritmo, espia por trás sorrindo (≈4,8–8 s), cobre de novo e abaixa a máscara no fim | AKU AKU BEAT |
| `g04_danca_house_original.mp4` (11/12) | 12 s, 784×1168, 24 qps, com som, fundo azul-marinho, com fones, câmera parada; **com tranco**: o movimento sai em rajadas a cada 4 quadros (6 vezes por segundo) | balança parada, levanta o joelho, passos para o lado e giro (≈1,2–6 s), groove com as mãos no peito (6–12 s); balança a cabeça a ≈111/min | DEEP HOUSE e o loop `loop_house`. Pedido do dono: "melhore esse looping" |
| `g05_danca_palmas_original.mp4` (11/12) | igual ao g04, também com o tranco de 4 quadros | palmas, mãos na cabeça, palmas no alto, pulinho com o joelho (≈4 s), groove com a mão na barriga (5–12 s) | TECHNO (veio sem pedido; dá para trocar de estação no `edl.json`) |

**Mais fluida (pedido do dono):** os clipes vêm a 24 qps; a versão "60fps_sem_som" é interpolada pelo ffmpeg
(`minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=none`, sem áudio; comparadas 3
configurações, essa deixa menos defeito no rosto quando o cabelo voa). Na montagem do terminal, a aproximação da câmera
do g02 é compensada (a Mandy fica do mesmo tamanho).

### Encaixe das animações (pedido do dono, 11/12)

"Todos sem som, muito fluidos, encaixados um no outro; se a estação toca 6 s, a animação dura 6 s, acelerando,
desacelerando e cortando o que não precisa." Feito por `clips/montar.py` com a lista de edição `clips/edl.json`:
1. Master de 120 qps de cada clipe (240 nos que têm tranco), com interpolação de movimento do ffmpeg; o `montar.py`
   gera sozinho os que faltam (`sh clips/masters.sh PASTA` só os adianta).
2. Cada estação escolhe trechos do clipe com uma velocidade. A velocidade casa o ritmo dos movimentos com o BPM da
   estação, medido pela energia de movimento quadro a quadro: o metal bate cabeça a 144/min (×1,04 = 150 BPM), o aku pula
   a 144/min (×0,806 = 116 BPM), a dança do g01 tem ≈111/min (×0,9 = 100 BPM do synthwave). Partes paradas passam mais
   rápido (a aproximação da câmera do metal a ×2,3). As trocas de velocidade são suaves (rampa de 0,25 s).
3. Cortes dentro do clipe só onde a pose é quase igual (procurados por comparação dos quadros), com fusão de 0,1 s.
   Ex.: no aku, 3,125 s → 4,125 s (ela atrás da máscara nos dois).
4. O fundo sai com IA, o zoom da câmera é desfeito (`clips/zoom_track.py` mede a escala pela faixa prateada do moletom;
   no g02 a câmera aproxima 2,1× em direção ao rosto) e todas ficam no mesmo tamanho e lugar: cabeça em x=540, topo em
   y=96, escala 1,65 sobre a altura do corpo inteiro no 1º quadro. A Mandy some embaixo como um busto (y 870–1005).
5. LO-FI e SYNTHWAVE usam o mesmo clipe em sequência (a dança começa na troca de estação). Entre clipes diferentes
   a troca é um glitch de sintonia de 0,3 s (faixas deslocadas, cores separadas, chuvisco e corte seco no meio), como
   trocar de canal: uma fusão comum deixava imagem dupla (a máscara aparecendo transparente). No terminal ele coincide
   com a estática da troca de estação.
6. **Tranco de 4 quadros (g04 e g05):** esses dois clipes vieram com o movimento em rajadas: a cada 4 quadros, um anda
   até 1,5× mais que os outros (6 vezes por segundo), e a fase da rajada muda no meio do clipe. Interpolar não resolve,
   porque a interpolação copia o ritmo irregular. `clips/ritmo.py` mede o movimento entre quadros, separa só o padrão de
   4 quadros (janela que anda pelo clipe) e grava o peso de cada intervalo. O `montar.py` dá a cada intervalo um tempo
   proporcional ao quanto ele anda, então a velocidade na tela fica constante. Batidas e pulos de verdade duram mais
   que 4 quadros e continuam. Masters de 240 qps para esses dois (menos arredondamento no tempo).
7. **Loop sem emenda (pedido do dono: "melhore esse looping"):** `loop_house` é um ciclo de 8 batidas a 122 BPM
   (2 compassos, 3,93 s) do groove do g04 (6,6–11,2 s), que volta do fim para o começo sem salto. O ponto de volta foi
   escolhido pela posição das duas mãos (pele sobre o moletom) e pela pose. Do último quadro ao primeiro há uma ponte
   de 3 intervalos interpolada por movimento, não uma fusão (que deixaria imagem dupla). Um loop com a dança inteira não
   fecha bem: nas pontas os braços estão em lugares muito diferentes e a ponte borrava as mãos.
- Saída: `clips/prontos/NN_estacao.mp4` (6 s cada, 1080×1080, 60 qps, sem som, fundo escuro com o brilho da cor da
  estação), `clips/prontos/sequencia.mp4` (LO-FI → SYNTHWAVE → DEEP HOUSE → TECHNO → AKU AKU → METAL, 36 s) e
  `clips/prontos/loop_house.mp4` + `loop_house_corpo.mp4` (o loop no enquadramento do terminal e de corpo inteiro). Conferido quadro a quadro: sem
  trancos dentro das estações; os únicos saltos são os cortes de sintonia, de propósito.
  `python3 clips/montar.py clips/edl.json clips/prontos --work PASTA` (`--plano` mostra só os tempos; `--rgba` grava os
  quadros com transparência para montar no terminal).

O que esse primeiro clipe mostrou:
- O fundo sai limpo com IA (cabelo e fones inclusos), então o fundo azul-marinho serve; não precisa ser preto nem verde.
- Corpo inteiro funciona: o terminal mostra do quadril para cima, ampliado 1,65× (fica um pouco suave, mas bom).
  Nas animações em que ela **fala**, pedir enquadramento da cintura para cima ("medium shot, waist up") deixa o rosto e a
  boca mais nítidos. Se o gerador tiver opção de resolução maior, usar.
- **Fones:** o primeiro veio com fones; manter fones em todas as animações para a Mandy não mudar de uma cena para outra.
- Ainda faltam as animações em que ela **fala** (abertura, conexão ambiente, locutora, tchau), a de **trocar a estação**
  (estende a mão para a direita e toca), **metal** (bate cabeça) e **aku aku** (dança de ilha).

## Primeira ideia (storyboard v1, 11/12/2026)

Rádio simples ao lado da Mandy, trocando 8 estações em ~1:08. Serve de base para as regras das animações abaixo.

## A tela (16:9)

- Fundo preto, com um brilho atrás da Mandy **na cor da estação** (LO-FI âmbar, SYNTHWAVE magenta, DEEP HOUSE ciano,
  TECHNO branco, METAL vermelho, AKU AKU verde, ORCHESTRAL dourado, NY laranja, NEXORA FM azul).
- **Mandy à esquerda**, do torso para cima, ocupando quase a altura toda.
- **Rádio à direita** (é para lá que ela olha e aponta): ON AIR, nome da estação bem grande, BPM, dial com as estações
  vizinhas, equalizador que pula com a música, volume (vai a MAX nas estações) e a próxima estação.
- Fala da Mandy escrita em cima do rádio; HUD e "log" do terminal nos cantos (`radio.tune('metal')`, `150 bpm`…).
- Troca de estação: clique + estalo de sintonia, a tela pisca, o nome entra com glitch e a estação nova entra **alta**.
  Com a música tocando, a tela pulsa no bumbo (TECHNO com estrobo nas bordas, METAL tremendo de leve).

## Roteiro (~1:08)

| # | Tempo | Cena | Fala (EN) | PT | Animação |
|---|---|---|---|---|---|
| 1 | 0:00–0:03 | Ligando | — | — | — (ela acende no escuro) |
| 2 | 0:03–0:08 | Oi | Hi! This is NEXORA Radio FM. | Oi! Essa é a NEXORA Rádio FM. | `01_oi` |
| 3 | 0:08–0:14 | A experiência | NEXORA isn't just a website. It's an experience, way beyond the usual. | A NEXORA não é só um site. É uma experiência, muito além do convencional. | `02_fala` |
| 4 | 0:14–0:17 | Olha e troca | Let's turn it up! | Bora aumentar o som! | `03_olha_radio` + `04_troca` |
| 5 | 0:17–0:22 | LO-FI BEATS | Lo-fi. | Lo-fi. | `05_lofi` |
| 6 | 0:22–0:27 | SYNTHWAVE | Synthwave! | Synthwave! | `06_synthwave` |
| 7 | 0:27–0:32 | DEEP HOUSE | Deep house! | Deep house! | `07_house` |
| 8 | 0:32–0:37 | TECHNO | Techno! | Techno! | `08_techno` |
| 9 | 0:37–0:42 | METAL | Metal! | Metal! | `09_metal` |
| 10 | 0:42–0:47 | AKU AKU BEAT | Aku Aku Beat! | Aku Aku Beat! | `10_aku` |
| 11 | 0:47–0:52 | ORCHESTRAL | Orchestral. | Orquestral. | `11_orquestra` |
| 12 | 0:52–0:57 | NY | New York! | Nova York! | `12_ny` |
| 13 | 0:57–1:03 | 19 estações | Nineteen stations. All original, made live in your browser. | Dezenove estações. Todas originais, criadas ao vivo no seu navegador. | `13_nexora` |
| 14 | 1:03–1:08 | Tchau | Turn it up, and keep hunting. See you on chain! | Aumenta o som e continua caçando. Te vejo on-chain! | `14_tchau` |

Em cada estação: ~0,6 s dela olhando e tocando no rádio (`04_troca`), o nome dito na entrada da música e ~4 s **só de
música alta**, com ela dançando. As mesmas animações servem para a versão em inglês (voz Brittney) e em português (voz Jessica).

## Animações para gerar (ChatGPT ou Grok)

**Para todas:**
- Subir a imagem de referência junto: `ref/mandy_referencia_torso.png` (e, se ajudar, `ref/mandy_referencia_corpo.png`).
- Horizontal 16:9, 1080p se der (720p serve), 5–8 s (as danças com 6 s ou mais), 24–30 qps.
- **Fundo preto liso.** Não precisa de tela verde: o vídeo é numa tela preta. Nada de cenário, texto ou logo.
- Câmera parada (sem zoom, sem mover), a Mandy no centro, do torso para cima.
- Começar e terminar numa pose parecida, olhando para a câmera, para emendar uma animação na outra.
- Quando ela olha ou aponta, é para a **direita de quem assiste** (onde fica o rádio). Se vier para o outro lado, eu espelho.
- O som das animações não importa: a música, a voz e os efeitos são colocados aqui. Nas de fala, a boca mexendo já basta.

**Prompt base** (em inglês, os geradores entendem melhor), sempre seguido da ação de cada animação:

> Use the attached image as the character reference: same face, black bob haircut with bangs, oversized royal-blue fleece
> hoodie with a horizontal silver reflective band across the chest and white drawstrings. Medium shot from the waist up,
> character centered, facing the camera. Static camera: no zoom, no pan, no cuts. Background: solid pure black, nothing else
> in the scene, no text, no logos. Soft cool blue rim light from the left, warm rim light from the right, soft key light on
> the face. Photorealistic 3D animation in the same style as the reference. Smooth natural motion. Start and end in a relaxed
> neutral pose looking at the camera. Action:

| Arquivo | Ação (colar depois de "Action:") |
|---|---|
| `01_oi` | She smiles and waves at the camera with one hand, saying hi in a friendly way. |
| `02_fala` | She talks to the camera enthusiastically with natural hand gestures; halfway through she opens her palm toward the right side of the frame, as if presenting something next to her. |
| `03_olha_radio` | She turns her head and eyes toward the right side of the frame, as if looking at a screen next to her, with a curious smile, then looks back at the camera. |
| `04_troca` | She reaches toward the right side of the frame with her index finger and taps a button in the air, then looks back at the camera, excited. |
| `05_lofi` | Chill lo-fi music is playing: she closes her eyes and slowly nods her head to the beat, relaxed, with a soft smile. |
| `06_synthwave` | Retro synthwave music is playing: she sways her shoulders smoothly side to side with a cool, confident look and a slight head tilt. |
| `07_house` | Deep house music is playing: she dances happily, bouncing her shoulders to the beat and raising one hand. |
| `08_techno` | Fast techno music is playing: she bobs her head quickly to the kick drum and pumps one fist in the air, full of energy. |
| `09_metal` | Heavy metal music is playing: she headbangs and raises one hand making the rock horns sign, hair flying. |
| `10_aku` | Tropical island percussion music is playing: she sways playfully side to side and drums in the air with both hands, big smile. |
| `11_orquestra` | Epic orchestral music is playing: she conducts an invisible orchestra with both hands, eyes closed, dramatic and elegant. |
| `12_ny` | A gritty New York hip-hop beat is playing: she nods her head to the beat with a confident attitude and makes rap hand gestures. |
| `13_nexora` | Upbeat electronic music is playing: she vibes happily, snapping her fingers and singing along softly. |
| `14_tchau` | She blows a kiss to the camera and waves goodbye with a big smile. |

## Montagem (quando as animações chegarem)

- Música: as próprias estações do site, renderizadas com o motor do site (como em `../w80-radio/render_station.js`), em
  volume alto nas estações e mais baixa por trás das falas longas.
- Voz: falas gravadas na ElevenLabs (inglês Brittney; português Jessica, se quiser a versão PT).
- Rádio, brilho por estação, glitch da troca, pulso no bumbo, legendas e cartão final desenhados quadro a quadro e
  sincronizados com a batida de cada estação.
