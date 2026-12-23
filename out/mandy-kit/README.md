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
| Lugares e objetos | `sets.js`, `den.js`, `props.js`, `boss_props.js` | mesa redonda, janela com persiana e raio, poltrona, neon MANDY FILES, rua molhada, chuva, moedas, carimbo, taça, velas |
| Motor | `gfx.js` | luz com sombra, persiana, espelho no preto laqueado, foco, desfoque de movimento, sépia que só guarda o vermelho |
| Música e ruídos | `band.py`, `score.py`, `fx.js`, `mix.py` | instrumentos de verdade (CC0), ruídos do site e do MANDY FILES, −14 LUFS |

## O que melhorou no modelo (nona versão, 23/12/2026)
Comparação em `ref/antes-depois.jpg`; as fotos novas são `ref/modelo-9-*.jpg` (as outras de `ref/` são dos filmes já feitos).
- **Cabelo:** 13 mil fios finos sobre um caimento liso que carrega a faixa de brilho, no lugar de tiras largas. Cada fio vira para a câmera e nunca some. Preto de verdade; abre um pouco nas bochechas e entra no queixo.
- **Franja:** cortada reta e cobrindo os restos da franja desenhada na foto (antes apareciam pedaços soltos na testa).
- **Rosto:** o cabelo e a franja fazem sombra na pele; sumiram as linhas finas nas bochechas (o relevo guardado em poucos degraus agora é lido entre eles); o batom não estoura com luz de baixo.
- **Pescoço próprio:** nos planos fechados o pescoço acabava num corte reto. Pode enquadrar mais baixo.
- **Chapéu:** feltro com pelo, aba com viés e costura, fita de gorgorão que veste a copa e um laço de alfaiate.
- **Casaco:** sarja no tamanho certo (as listras grandes na gola eram a trama ampliada), alças deitadas nos ombros com o botão no lugar, nó de gravata de verdade.
- **Luvas:** couro com grão e vinco nas juntas (parecia látex), algodão de malha fina, costura menor.
- **Motor:** o vermelho derrete no marrom em vez de ser recortado; vermelho iluminado continua vermelho.
- Custo: cada quadro com ela na tela fica uns 30% mais lento de gravar.

**Bancada `model.html`:** ela e as luvas sempre sob as mesmas onze luzes. Depois de mexer no modelo, comparar com as fotos de antes:
`PAGE=model.html node rec.js preview 0,1,2,3,4,5,6,7,8,9,10 6` (precisa das tomadas de rosto citadas em `SHOT`, no começo de `model.js`).

## Direita e esquerda (erro corrigido em 23/12/2026)
`hand.py` esculpe uma mão **direita**: palma para baixo, dedos para a frente (+z), polegar para +x. A esquerda é o espelho (`scale.x = -1`) e gira para o **outro lado** (`side = -1` em `onTable`, `sets.js`).
Teste de sempre: palmas na mesa, os dois polegares apontam um para o outro; palmas para cima, apontam para fora; ao virar, o polegar passa por cima. No CLEAN HANDS original elas estavam trocadas.

## Gravar
`bash build.sh` junta `film_head.js`, `film_tail.js` e `film_scenes.js` em `film.js`; rodar de novo a cada mudança. O resto é igual a `../clean-hands/README.md` e `../the-boss/README.md` (os cuidados estão lá).
