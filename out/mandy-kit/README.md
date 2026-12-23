# MANDY KIT: a Mandy detetive em 3D, pronta para o próximo filme

Pasta única para começar um filme do MANDY FILES. Copie a pasta inteira para `out/<nome-do-filme>/` e troque só a história (cenas, atuação, música). Aqui não há nenhum caso: os arquivos de cena são
o exemplo do último filme montado (THE PARTNER). Fotos de como ela deve ficar: `ref/`.

## Preparar a máquina
`bash setup.sh PASTA` (modelos do rosto, instrumentos gravados, three.js e pacotes do Python; ~9 GB) e depois `source PASTA/env.sh`. `PART=face`, `PART=band` e `PART=js` baixam uma parte só.

## O que tem
| Peça | Arquivo | Como se usa |
|---|---|---|
| Rosto vivo | `face.py`, `lids.py`, `acting.py`, `align.py` | A pose séria do terminal (`assets/mt/b05`) ampliada, com batom, movida quadro a quadro (LivePortrait) e nítida (GFPGAN). `acting.py` é a atuação: cabeça, olhos, pálpebras, piscadela, boca pela letra da fala |
| Olhos que refletem | `iris.py`, `mandy.js` | A íris leva a janela, a lanterna, o fogo: o que ela vê aparece pequeno e curvo no olho |
| Cabelo, chapéu, casaco | `mandy.js` | `const M = mandy()`; por quadro: `await M.load(tomada, t)` e `M.set(tomada, t)`; `M.U` são os ajustes (`pu` pupila, `lg` brilho do batom, `tk` lanterna no olho, `rl`/`rs` janela no olho, `eg` brilho da piscadela) |
| Mãos | `hand.py` → `hand.bin`, `hands.js` | `hand('white' \| 'black' \| 'red' \| 'brass', 'fine' \| 'far')`; `POSE`, `blend`, `alive`; manga, punho, fichas, lanterna |
| Gente de terno | `bust.py` → `bust.bin`, `hands.js` | `sitter(i)`, `arm(…)` |
| Lobo e patas | `wolf.py` → `wolf.bin`, `wolf.js` | silhueta com pelo e dois olhos acesos |
| Lugares e objetos | `sets.js`, `den.js`, `props.js` | mesa redonda, janela com persiana e raio, poltrona, neon MANDY FILES, rua molhada, chuva, moedas, carimbo, taça, velas |
| Motor | `gfx.js` | luz com sombra, persiana, espelho no preto laqueado, foco, desfoque de movimento, sépia que só guarda o vermelho |
| Música e ruídos | `band.py`, `score.py`, `fx.js`, `mix.py` | instrumentos de verdade (CC0), ruídos do site e do MANDY FILES, −14 LUFS |

## Direita e esquerda (erro corrigido em 23/12/2026)
`hand.py` esculpe uma mão **direita**: palma para baixo, dedos para a frente (+z), polegar para +x. A esquerda é o espelho (`scale.x = -1`) e gira para o **outro lado** (`side = -1` em `onTable`, `sets.js`).
Teste de sempre: palmas na mesa, os dois polegares apontam um para o outro; palmas para cima, apontam para fora; ao virar, o polegar passa por cima. No CLEAN HANDS original elas estavam trocadas.

## Gravar
Igual a `../clean-hands/README.md` e `../the-boss/README.md` (os cuidados estão lá).
