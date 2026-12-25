# A Mandy da página MANDY FILES (24/12/2026)

Pedido do dono: "agora voce vai aprimorar as animacoes da mandy de dentro do mandy files no site, otimize melhore e etc".
É a Mandy dos filmes (`../mandy-kit/`: mesmos modelos, mesma atuação), gravada em clipes curtos sem fundo para a mesa dela em `/mandyfiles`.
Antes, a página usava o busto do terminal pintado de sépia, com o chapéu desenhado por cima.

- **`acting.py`**: a atuação de cada clipe (o que ela olha, sente e diz). **Todo clipe sai de uma pose e volta para a mesma pose, parado**: por isso qualquer um emenda no outro sem corte.
  - espera: `idle1`, `idle2`, `idle3` · olha o jogo: `look_r`, `look_l` (à direita e à esquerda da imagem) · gestos: `brim` (dois dedos no chapéu e piscadela), `loupe` (lupa), `hush` (dedo nos lábios), `no`, `yes`, `think`
  - **com as mãos (25/12/2026; o dono: "ela tem poucas animacoes, precisamos deixar ela mais completa"):** `point_l`, `point_r` (aponta para o quadro), `coin` (moeda no ar), `tie` (fecha a gola do sobretudo com as duas mãos), `chin` (mão no queixo), `snap` (estalo), `wag` (dedo que nega), `clap` (três palmas), `coffee`, `watch` (relógio de bolso), `photo` (mostra uma prova), `whisper` (segredo ao pé da mão), `wink` (piscadela), `hat` (puxa a aba sobre os olhos)
  - **só o rosto:** `laugh`, `wow`, `sigh`, `read`, `groove` (no tempo do jazz da página, 76 BPM) e `doze` (cochila; a página para o clipe com ela dormindo e continua quando a pessoa volta)
  - `talk1` a `talk6`: os jeitos de falar (cabeça e sobrancelhas de seis falas gravadas, sem a boca).
- **A boca: `lips.py`** (25/12/2026; o dono: "ela so deve mecher a boca quando tiver linhas de dialogo" e "voce tambem fara um trabalho de sincronizar as falas com a boca da mandy para nao ficar estranho"). **Nenhum clipe tem boca que fala.**
  Uma folha guarda os 90 formatos que a boca dela faz (mesmo modelo, mesma luz); para cada gravação, em inglês ou português, há só uma letra por trinta avos de segundo dizendo qual formato. A página (`../../scripts/mandy_files_lips.js`) põe o
  formato no rosto, onde a cabeça estiver, pelo relógio do som, em qualquer gesto. Se a mão ou a xícara passa na frente da boca (`b` no `data/mandy_lips.json`), a voz espera. Fala só escrita mexe a boca enquanto as palavras aparecem.
  - **Fala nova gravada: `python3 lips.py words`** (segundos por fala; só precisa dos modelos do Ditto em `NXV_MODELS`) e o build. O teste reprova se uma gravação da página ficar sem a boca.
  - Clipe novo ou modelo mudado: `lips.py track CLIPE`, `lips.py write`. Modelo mudado: também `acting.py gen/tex/poses mouths`, `lash.py`, `loop.js mouths`.
- **`loops.js`** / `loops.html` / `loop.js`: a cena (uma luz, uma câmera) e o gravador, 30 quadros por segundo, com transparência. Os arquivos que não estão aqui vêm do kit. Roupa: **sobretudo preto** do guarda-roupa do kit (`wardrobe.js`, escolhido entre 5 modelos; o dono: "faça o melhor trabalho com esse modelo"), com gola levantada e gola alta de tricô; `?w=suit` = o terno de risca de antes. Luvas de couro caramelo (preta, a mão sumia na roupa). Luz de abajur: poça dourada no rosto, casaco escuro mas com a lapela legível, contorno dourado e vermelho (`LT`). Quando ela abaixa a cabeça, o chapéu fica um pouco para trás (`BR`): os olhos nunca somem na aba.
- **`office.js`**: os 14 gestos de mão e os objetos. Cada gesto é uma linha de instantes: onde fica um ponto da mão, para onde vai o antebraço, para onde olha a palma, como estão os dedos (`P`). Os instantes são os mesmos do `acting.py`. Provar um gesto sem gerar o rosto: `node loop.js idle1 x 0 5 "of=coffee&u=1.9"`.
- **`../../scripts/mandy_noir.py`**: dos quadros aos arquivos do site (`assets/noir/`, `data/mandy_noir.json`). **`../../scripts/mandy_files_act.js`**: o tocador e quando ela faz cada coisa.

**Medidas (25/12/2026; o dono: "corrigindo as proporções"):** o corpo tinha sido feito um quarto menor do que a cabeça pede. Agora, numa mulher magra com a cabeça de 21 cm: ombros de 44 cm (eram 34), pescoço de 31 cm de volta (era 24), mão de 17 cm (era 15). Uma unidade = 2,9 cm. Mudar em `BODY` (`wardrobe.js`) e `SIZE` (`hands.js`), e conferir os gestos de mão numa folha.

## Fazer de novo (ou um clipe novo)

`source` do ambiente do kit (`../mandy-kit/README.md`: modelos em `NXV_MODELS`, OpenVINO em `NXV_OV`), depois:

```
export NXV_WORK=PASTA SITE_OV=PASTA/ov OVER=PASTA/ov       # src.png, depth.npy e node_modules/three na PASTA, como no kit
python3 acting.py takes                                     # o jeito de cada fala (uma vez)
for i in 0 1 2; do python3 acting.py gen CLIPE $i 3 & done  # rostos: 3 GB por processo, ~0,2 por segundo cada; nunca passar de 15 GB no total
python3 acting.py tex CLIPE; python3 acting.py poses CLIPE; python3 ../mandy-kit/lash.py
for j in 0 1 2 3; do node loop.js CLIPE $j/4 & done         # node loop.js CLIPE x 12,40 = quadros soltos em PASTA/prev
python3 ../../scripts/mandy_noir.py CLIPE
python3 lips.py track CLIPE; python3 lips.py write          # onde a boca está em cada quadro; e depois o build
```

Clipe novo: item em `SHOTS` (começa e termina em `HEAD`/`BASE`, 2,5 a 5 s); gesto de mão em `OFFICE` no `office.js`, com o nome do clipe; quando usar em `nxMnKey` (com uma fala), `nxMnAfter` (depois dela) ou `own` (na espera) no `mandy_files_act.js`; barulho em `nxMnFx`. Fala já gravada que tem gesto próprio: `VG` no `acting.py` e `SPOKEN` no `mandy_noir.py`.
