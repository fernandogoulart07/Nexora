# A abertura do site: quatro filmes, um por visita (26/12/2026)

**Fora do site desde 26/12/2026**, a pedido do dono ("muito bizarro"). No lugar entrou a entrada minimalista (`scripts/intro_min.py`; vídeo em `NEXORA-Minimal-Intro-PC.mp4`). O trabalho da Mandy de perto parou em `closeup/alive.py`.

O dono: "Quero a intro dois, tire o Beta e deixe só o nome Nexora e o start pequeno. Porém quero que faça mais 3 versões com essa ideia para gerar aleatoriedades e quero que aprimore o vídeo, ele parece ter
ficado muito amador. Faça os 3 aprimorados e suba no site."

Uma ideia só, o holofote, contada de quatro jeitos. Todos terminam com o nome aceso e a Mandy olhando para nós; dali, cada letra voa para o nome no alto da página.

| Filme | O que acontece | Duração |
|---|---|---|
| `lamp` A LÂMPADA | a luz acende atrás da cabeça dela; as letras pegam fora de foco, de duas em duas, a lente acha o nome e ela abre os olhos | 6,3 s |
| `search` O HOLOFOTE PROCURA | um canhão de luz corre pelas letras apagadas, passa por ela, para e volta; o nome acende inteiro | 6,2 s |
| `eyes` OS OLHOS | só o rosto dela no escuro; o nome acende letra por letra no reflexo dos olhos, uma luz dá a volta e a revela; as luzes caem uma por uma enquanto uma linha de neon escreve NEXORA | 6,6 s |
| `puddle` A POÇA | o nome acende de cabeça para baixo na água do chão; a câmera sobe e ela está embaixo dele | 6,6 s |

Cada um existe deitado (1920×1080) e em pé (900×1800, celular), com o som dentro do próprio vídeo.

## Por que não parece mais amador
Nada é desenhado. O letreiro é um objeto de verdade no Blender (caixas de aço, um tubo de luz em cada letra, parede de concreto, chão molhado). A Mandy é a **foto dela do site** (`assets/mt`), ampliada 4×, com o
relevo medido na imagem, 79 mil fios de cabelo e a lã do moletom em fibras, para a luz bater nela como numa pessoa. Cada lâmpada é calculada sozinha, então o filme acende uma por uma e o rosto reage a cada letra.
Os olhos abrindo e o sorriso são quadros do rosto dela (o mesmo caminho do `out/mandy-kit`) postos embaixo dessa luz. Por cima: desfoque de lente, névoa, poeira, brilho de filme e grão.

## OS OLHOS, 2ª versão, com a Mandy refeita (26/12/2026, `closeup/`)
O dono: "Quero o vídeo 3, mas sem a câmera se afastar e mostrar Nexora no painel. Coloque ela se revelando e Nexora sendo escrito enquanto a tela escurece. Aprimore o modelo 3D dela."
- **O modelo de perto:** o mesmo rosto, com detalhe que a foto pequena não tinha (poros, cílios, fios da sobrancelha: `paint.py`); relevo 16× mais denso (`relief.py`, `model.py`); **globos oculares de verdade** atrás das pálpebras,
  com córnea, linha de lágrima e íris; cílios e sobrancelhas fio a fio; 97 mil fios de cabelo em mechas dentro de mechas (`hair.py`). A luz é calculada com 16 lâmpadas separadas (`hero.py`).
- **O filme** (`film.py`): ela pisca, segue as letras e depois a caneta com o olhar, e sorri. A câmera nunca sai do rosto.
- **Refazer:** na pasta `S/hd` (ao lado de `S/m`, do `prep.sh`): `paint.py` → `relief.py` → `hair.py` → `model.py` e `model.py shut` → `hero.sh 2064 64`. Depois os passos 3 a 5 abaixo, com `HD=S/hd`.
- `paint.py` e `relief.py` usam 9 a 11 GB de memória: nunca junto com o Blender.
- **Relevo e borda:** antes de alisar ou ampliar o relevo, continuar ele para fora da figura. Com o vazio (zero) entrando na conta, a borda do cabelo sai serrilhada.

## Refazer
Precisa de `NXO` (pasta de trabalho), `pip install bpy numpy scipy opencv-python pillow OpenEXR oidn pyamg` e os modelos do rosto (`out/mandy-kit/setup.sh`).
1. `prep.sh FOTO PASTA`: amplia, mede o relevo e penteia (`photo.py`, `geo.py`, `strands.py`; `figure.py` = corpo inteiro). `face07.py marks|gen` + `marks.py` + `shift.py` = os quadros do rosto.
2. `queue.sh set:A:26 m:A:m:445:300:930:.9355:1424:40 …`: cada cenário (`set.py`) e cada Mandy (`mandy.py`) no Blender, uma imagem por lâmpada, limpas pelo `light.py`. ~5 a 10 min cada, em 4 núcleos.
3. `python3 films.py still search ver.jpg 1.0 2.9 5.4` (olhar), `python3 films.py part search 0/4` (os quadros, 60 por segundo, ~1,3 s cada; 4 de uma vez), `python3 films.py names` (onde fica cada letra no fim).
4. `NXV_WORK=PASTA python3 sound.py search $NXO/snd/search.wav`: a trilha, com os instrumentos de `../nexora-intro/mix.py` e os efeitos do site.
5. `python3 site_pack.py enc search`, `enc searchv` e, com todos prontos, `python3 site_pack.py pack` → `assets/open/` e `data/site_open.json`. Depois, o build do site.

- O tempo de cada coisa está no começo de cada filme (`films.py`); o `sound.py` usa os mesmos tempos: mudar nos dois.
- No site: `scripts/opening.py` e `opening.js`. Ver um deles: `?open=lamp`, `search`, `eyes` ou `puddle`.
- **`cv2.warpPolar` precisa de `WARP_FILL_OUTLIERS`**: sem isso, o que cai fora da imagem é lixo da memória, e um canto do quadro pisca branco de vez em quando.
