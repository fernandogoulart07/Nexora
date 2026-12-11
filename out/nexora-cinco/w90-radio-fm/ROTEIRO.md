# NEXORA RADIO FM: vídeo da Mandy com as rádios (roteiro e animações para gerar)

Ideia do dono (11/12/2026): um vídeo todo personalizado. Tela preta estilo terminal, a Mandy **bem grande, do torso para
cima** (ela é o destaque), o rádio NEXORA FM ao lado. Ela diz oi, apresenta a NEXORA como uma experiência além do
convencional e vai trocando as estações: olha para o rádio, toca, fala o nome, e a música entra **bem alta** enquanto ela
dança e curte cada estilo. As animações da Mandy o dono gera no ChatGPT ou no Grok; o resto (rádio, música, voz, efeitos,
legendas) é montado aqui.

Storyboard: `storyboard/NEXORA-Radio-FM-storyboard.jpg` (todos os quadros) e `storyboard/frames/NN.jpg` (cada quadro em 1920×1080).
As poses do storyboard são imagens do site, só como referência; no vídeo entram as animações geradas, no mesmo enquadramento.
Refazer o storyboard: `python3 storyboard/crop.py`, `node storyboard/render.js` e `node storyboard/render_sheet.js`.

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
