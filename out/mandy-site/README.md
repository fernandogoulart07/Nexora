# A Mandy da página MANDY FILES (24/12/2026)

Pedido do dono: "agora voce vai aprimorar as animacoes da mandy de dentro do mandy files no site, otimize melhore e etc".
É a Mandy dos filmes (`../mandy-kit/`: mesmos modelos, mesma atuação), gravada em clipes curtos sem fundo para a mesa dela em `/mandyfiles`.
Antes, a página usava o busto do terminal pintado de sépia, com o chapéu desenhado por cima.

- **`acting.py`**: a atuação de cada clipe (o que ela olha, sente e diz). **Todo clipe sai de uma pose e volta para a mesma pose, parado**: por isso qualquer um emenda no outro sem corte.
  - espera: `idle1`, `idle2`, `idle3` · olha o jogo: `look_r`, `look_l` (à direita e à esquerda da imagem) · gestos: `brim` (dois dedos no chapéu e piscadela), `loupe` (lupa), `hush` (dedo nos lábios), `no`, `yes`, `think`
  - falas: `clean1`, `clean2`, `clean3`, `funded`, `side`, `burnall`, `hint` = as gravações em inglês que a página já usa, com a boca certa; nas falas sem gravação servem de fala qualquer.
- **`loops.js`** / `loops.html` / `loop.js`: a cena (uma luz, uma câmera) e o gravador, 30 quadros por segundo, com transparência. Os arquivos que não estão aqui vêm do kit. Roupa seca (no kit ela sai da chuva), casaco escuro (`COAT`) e luz de abajur: poça dourada no rosto, casaco na sombra, contorno dourado e vermelho (`LT`).
- **`../../scripts/mandy_noir.py`**: dos quadros aos arquivos do site (`assets/noir/`, `data/mandy_noir.json`). **`../../scripts/mandy_files_act.js`**: o tocador e quando ela faz cada coisa.

## Fazer de novo (ou um clipe novo)

`source` do ambiente do kit (`../mandy-kit/README.md`: modelos em `NXV_MODELS`, OpenVINO em `NXV_OV`), depois:

```
export NXV_WORK=PASTA SITE_OV=PASTA/ov OVER=PASTA/ov       # src.png, depth.npy e node_modules/three na PASTA, como no kit
python3 acting.py takes                                     # a boca de cada gravação (uma vez)
for i in 0 1 2; do python3 acting.py gen CLIPE $i 3 & done  # rostos: 3 GB por processo, ~0,2 por segundo cada; nunca passar de 15 GB no total
python3 acting.py tex CLIPE; python3 acting.py poses CLIPE; python3 ../mandy-kit/lash.py
for j in 0 1 2 3; do node loop.js CLIPE $j/4 & done         # node loop.js CLIPE x 12,40 = quadros soltos em PASTA/prev
python3 ../../scripts/mandy_noir.py CLIPE                   # e depois o build
```

Clipe novo: item em `SHOTS` (começa e termina em `HEAD`/`BASE`, 2,5 a 4,5 s); gesto de mão em `GEST` no `loops.js`; quando usar em `nxMnKey` no `mandy_files_act.js`.
