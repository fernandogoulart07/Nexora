# MANDY KIT: a Mandy detetive em 3D, pronta para o próximo filme

Pasta única para começar um filme do MANDY FILES. Copie a pasta inteira para `out/<nome-do-filme>/` e troque só a história (cenas, atuação, música). Aqui não há nenhum caso: os arquivos de cena são
o exemplo do último filme montado (THE PARTNER). Fotos de como ela deve ficar: `ref/`.

## Preparar a máquina
`bash setup.sh PASTA` (modelos do rosto, instrumentos gravados, three.js e pacotes do Python; ~9 GB) e depois `source PASTA/env.sh`. `PART=face`, `PART=band` e `PART=js` baixam uma parte só.

## O que tem
| Peça | Arquivo | Como se usa |
|---|---|---|
| Atuação | `acting.py` (a partitura de cada tomada), `perform.py` (quem toca), `move.py`, `align.py` | Em `acting.py` se escreve só o que ela olha, sente e diz, com o segundo de cada coisa. `perform.py` faz o corpo: o olho salta primeiro e a cabeça vem atrás, a fala mexe o rosto todo, ela respira |
| Rosto vivo | `face.py`, `eyes.py`, `lids.py` | A pose séria do terminal (`assets/mt/b05`) ampliada, movida quadro a quadro (LivePortrait) e nítida (GFPGAN), com olhos que giram de verdade, batom e cílios pintados pelos 203 pontos do rosto |
| Gestos | `gestures.js` | `const S = salute(M, {side, kind})` e, por quadro, `S.set(t, instante)`: dois dedos na aba do chapéu e um estalo do pulso. `loupe(M, {hold})`: a lupa sobe até um olho. `hush(M, {hold})`: o dedo de luva nos lábios. Os dois seguem o rosto, onde a cabeça for (o `set` recebe também a posição da câmera). A luz tem de vir do lado oposto à mão, senão a sombra cobre o rosto |
| Olhos que refletem | `mandy.js` | A íris leva a janela, a lanterna, o fogo: o que ela vê aparece pequeno e curvo no olho |
| Casaco, camisa, gravata; cílios | `trench.py` → `trench.bin`, `lash.py` → `lash.bin` | Peças inteiras, com avesso e espessura. Tomada nova de rosto: rodar `python3 lash.py` depois dela (os cílios seguem os pontos das pálpebras) |
| Cabelo, chapéu, casaco | `mandy.js` | `const M = mandy()`; por quadro: `await M.load(tomada, t)` e `M.set(tomada, t)`; `M.U` são os ajustes (`pu` pupila, `lg` brilho do batom, `tk` lanterna no olho, `rl`/`rs` janela no olho, `eg` brilho da piscadela) |
| Mãos | `hand.py` → `hand.bin`, `hands.js` | `hand('white' \| 'black' \| 'red' \| 'brass', 'fine' \| 'far')`; `POSE`, `blend`, `alive`; manga, punho, fichas, lanterna |
| Gente de terno | `bust.py` → `bust.bin`, `hands.js` | `sitter(i)`, `arm(…)` |
| Os três lobos | `wolf.py` → `wolf.bin`, `suit.py` → `suit.bin`, `wolf.js` | `wolf({who: 'boss' \| 'partner' \| 'runner'})` e, por quadro, `userData.set({t, turn, nod, tilt, jaw, snarl, grin, frown, ear, look, open, eyes, fire})`: o Chefão (chapéu, charuto, cicatriz, risca de giz), o Sócio (gravata de bolinhas, dentes) e o Reincidente (magro, orelha mordida, sempre de saída). Ver os três: `pack.html` |
| Lugares e objetos | `sets.js`, `den.js`, `props.js`, `boss_props.js` | mesa redonda, janela com persiana e raio, poltrona, neon MANDY FILES, rua molhada, chuva, moedas, carimbo, taça, velas |
| Motor | `gfx.js` | luz com sombra, sombra de contato e de canto, persiana, vidro que aumenta (`GLASS`), espelho no preto laqueado, foco, desfoque de movimento, sépia que só guarda o vermelho |
| Música e ruídos | `band.py`, `stage.py`, `score.py`, `fx.js`, `mix.py` | instrumentos de verdade (CC0), ruídos do site e do MANDY FILES, −14 LUFS. Melodia de sopro ou de arco: `Part.line([(t, nota, segundos, acento)…])`; cada músico no seu lugar: `stage.place(som, 'sax')` e `stage.tail(…)`. Exemplo inteiro: `test-score.py` |
| Recortada, sem fundo | `F.mt` no `gfx.js` | `F.mt.value = 1` grava a figura com transparência, para pôr em cima de papel, letra ou outro vídeo (`../mandy-promos/clip.js`) |
| **Encerramento (padrão do dono, 24/12/2026)** | `sets.js` (neon), `../mandy-promos/lib.js` (`endCard`) | Letreiro MANDY FILES e, quando o vídeo mostra o endereço do site, **`nexorapons.app/mandyfiles`**, nunca só `nexorapons.app`. O endereço fica inteiro na tela por mais de 1 s |
| Conferência | `textcheck.js` | `node textcheck.js PASTA SEGUNDOS`: legendas que se encostam, saem da tela ou somem depressa demais. Rodar antes de gravar |

## O que melhorou agora (décima quinta versão, 25/12/2026)
Pedido do dono: "siga aprimorando os modelos 3d, a Mandy ficou bonita nesse vídeo". O rosto, as poses e a luz continuam os mesmos; mudou o acabamento. Fotos: `ref/modelo-15-*.jpg` (antes e depois na mesma cena).
Base: a décima quarta versão (commit 38c74ba7, branch `claude/stoic-ramanujan-l9nbma`). Mudaram `gfx.js`, `mandy.js` e `hands.js`; `blue.js` é novo e tem de ir junto na cópia.
- **Cabelo (`mandy.js`):** corte limpo, com pontas finas que viram para dentro do queixo (antes, dentes de pente); os fios não ficam mais pontilhados na luz e aparecem também na sombra, sem clarear o preto.
- **Pele:** sombra sem grão, com a borda um pouco quente, como pele de verdade; linha do queixo lisa; a pálpebra faz sombra no olho e a de baixo tem um fio de umidade.
- **Boca:** um brilho só, contínuo, que segue o lábio. Antes o reflexo da foto abria um buraco branco e picotado no batom.
- **Luvas pretas e vermelhas (`hands.js`):** couro com poro fino, pregas no punho e nas dobras dos dedos, costura em volta do polegar e na lateral.
- **Chapéu e casaco:** a sarja não faz mais ondas na gola; gota de chuva longe da câmera some em vez de virar poeira. Cena seca: `L.wK.value = 0` (1 = com gotas, o padrão).
- **Ternos vistos de costas:** pano por igual, sem manchas.
- **Sombra da lâmpada (`gfx.js`, `shadow`):** nítida perto do objeto e macia longe dele. O grão uniforme vem de `blue.js` (feito por `blue.py`): usar `ign(n)` no lugar de `h2(gl_FragCoord.xy…)` em qualquer sorteio novo.
- Custo: cerca de 20% a mais por quadro. **Nome proibido em shader:** nada que comece com `gl_` (o rosto some e o erro só aparece no fim da gravação).

## Antes (décima quarta versão, 24/12/2026: a mesa dela no site)
Veio dos clipes da página MANDY FILES (`../mandy-site/`).
- **Chapéu (`mandy.js`):** o vinco dos lados é mais raso e mais largo; antes virava dois riscos pretos na copa. O vinco fundo de antes está no histórico (`git log -p mandy.js`).
- **Pose em comum (`../mandy-site/acting.py`, `score`):** amarra o começo e o fim de uma atuação na mesma pose, sem velocidade. Serve para qualquer clipe que precise emendar em outro.
- **Meia taxa de quadros:** `gen` pode fazer só os quadros ímpares (30 por segundo); `lash.py` e as íris completam o meio do caminho. Pasta de saída: `SITE_OV`.
- **Luz de abajur (`LT` e `gob` no `../mandy-site/loops.js`):** poça dourada no rosto, casaco na sombra, persiana só na camisa, contorno dourado e vermelho. O dono achou o casaco claro feio: usar esta luz como ponto de partida, com o casaco
  escuro (`COAT`) e `F.sp` em .5, que deixa o âmbar aparecer (em .92 a luz quente virava bege).
- **Brilho sem corte (`gfx.js`, `spot`):** o reflexo agora some aos poucos na virada da luz; antes deixava linhas duras no chapéu e manchas no casaco.

## Antes (décima terceira versão, 24/12/2026: Natal)
Veio do filme THE NAUGHTY LIST (`../the-naughty-list/`).
- **Roupa de Natal (`xmas.js`):** gorro de veludo que veste a cabeça dela (`const H = crown(M)`; por quadro `H.set(t)`), barra de pelo e pompom com peso; `santa()` é o gorro avulso (no letreiro, num lobo). Árvore, presentes, laço, neve que cai
  e neve assentada, pisca-pisca, duende, galhada de rena, nariz aceso, barba falsa com elástico: `dressUp(lobo, 'boss' | 'partner' | 'runner')`.
- **Pelo branco de verdade (`wolf.js`, `coat({wh})`):** a luz atravessa o fio e a sombra fica clara. Com `wh: 0` (o padrão) os lobos continuam como eram.
- **Árvore nos olhos dela (`mandy.js`, `M.U.tr` e `M.U.trt`):** pequena, curva e piscando; 0 = desligada.
- **Ruídos novos (`fx.js`):** pé de meia, guizo, papel que desenrola, lápis, caixa que se mexe, elástico, flash, carvão, vento.
- **Natal em papel cortado** (vídeos After Effects): `../xmas-update/yule.js`.

## O que melhorou na décima segunda versão (24/12/2026)
Pedido do dono: "faca mais aprimoracoes amandy agora e aos lobos que sao os antagonistas". Fotos: `ref/modelo-12-*.jpg` e `ref/lobo-*.jpg`.
- **Casaco de verdade:** um trench inteiro (mangas, lapelas cruzadas, alças, a pala do ombro direito), com espessura, avesso e costura de linha clara; antes eram placas. A gola levanta e abraça o pescoço.
- **Camisa e gravata:** colarinho com pé, dobra e pontas; gravata de sarja com nó de alfaiate.
- **Cílios e sobrancelhas de fio:** crescem da pálpebra e abrem e fecham com ela; na piscadela eles se juntam em leque. Antes eram pintados na foto.
- **Íris:** fibras, anel escuro na borda e a luz que atravessa o olho do lado oposto da lâmpada.
- **Três lobos com cara própria** (acima): viram a cabeça, franzem, mostram os dentes, rugem, mexem as orelhas; pelo em três comprimentos, bigodes, nariz molhado, terno com ombro e lapela de corte limpo. A boca abre no máximo .37: mais que isso rasga.

## O que melhorou na décima primeira versão (24/12/2026)
Pedido do dono: "ja faca a aprimoracao novamente, sempre aprimorando". Antes e depois: `ref/antes-depois-11.mp4`; fotos: `ref/modelo-11-*.jpg`.
- **Luz que encosta:** onde duas coisas se aproximam a luz some um pouco (dobra, canto, embaixo da aba, dedo no lábio), e tudo que fica entre a lâmpada e uma superfície deixa sombra nela. É o que tira a cara de
  boneco. O vermelho ganhou lado escuro: dá para ler as dobras da fita e do forro.
- **Rosto com volume:** o nariz faz sombra na bochecha e o queixo no pescoço; a linha do queixo é dela, não a borda da foto; o pescoço foi esculpido, com tendões, e aparece em qualquer enquadramento.
- **Cabelo em mechas:** cada lado são umas 20 mechas redondas, com pontas desiguais, que vêm para a frente perto do rosto. O brilho é uma faixa que dá a volta na cabeça e anda com a lâmpada; a luz vermelha pega no contorno.
- **Chapéu:** laço de gorgorão com duas alças de cada lado e nó, fita assentada na aba; a aba não faz mais sombra em si mesma.
- **Casaco:** pregas que descem dos ombros, lapela com espessura, costura da manga.
- **Lupa:** o vidro aumenta e entorta de verdade o que está atrás, com a janela refletida nele.
- **Dedo nos lábios:** segue a boca. O "shh" é a voz dela: o som de "sh" de quatro falas gravadas, segurado por mais tempo.
- **Música:** os sopros tocam a frase num fôlego só (uma nota derrete na outra, a força é um arco, mais forte é mais brilhante, o vibrato chega tarde, ouve-se a respiração) e a banda está num clube pequeno: cada um no
  seu lugar, com os ecos das paredes calculados para aquele lugar. A banda respira junta e cada músico tem o seu atraso.
- **Voz:** o "s" não sai mais estridente (`deess` em `mix.py`).
- **Ver:** `PAGE='test.html?ord=k1&lupe=1.15&hold=4.0' node rec.js preview 1.5,2,4.9 4` e `PAGE='test.html?ord=k2&hush=1.5' node rec.js preview 2 4`; o vídeo inteiro: `test-rec.js` com `FULL=1`, `test-score.py`, `test-film.py`.

## O que melhorou na atuação (décima versão, 23/12/2026)
Pedido do dono: "aprimore as animacoes da mandy ao maximo". Antes e depois: `ref/antes-depois-atuacao.mp4`.
- **A fala mexe o rosto inteiro.** Antes a boca abria e fechava por letra. Agora o Ditto ouve a gravação e devolve o que o rosto de uma pessoa faz ao dizer aquilo: lábios, queixo, bochechas, sobrancelhas e a
  cabeça. Cada fala sai em 4 tomadas e se escolhe uma, como com um ator.
- **Olhos de verdade.** O modelo só virava os olhos uns 6 graus. `eyes.py` desenha o globo, a íris e a sombra da pálpebra: olham até 24 graus para o lado e ficam presos em quem olham enquanto a cabeça vira.
- **Ordem de gente:** olho, depois cabeça, depois ombro. Piscadas que nascem dos saltos do olhar, nunca em intervalo certo. Nada anda em seno; o que nunca para é um ruído lento.
- **Um rosto por quadro:** 60 por segundo, sem quadro inventado no meio.
- **Batom:** o mesmo vermelho em todos os quadros, com o volume dos lábios: o de cima escuro, o de baixo com brilho.
- **Piscadela:** fecha com a bochecha, puxa o canto da boca, cílios em leque.
- **Cabelo com peso:** cada lado são duas correntes de cinco pesos penduradas na cabeça, uma leve e uma pesada; cada fio fica entre as duas. Balança depois dela, assenta devagar e não entra no rosto.
- **Chapéu e casaco:** o chapéu tem inércia; o peito sobe quando ela respira e os ombros seguem a cabeça, tarde e pouco.
- **Bancada de atuação `test.html`:** as tomadas em sequência, sempre sob a mesma luz. `PAGE='test.html?ord=r3' node rec.js preview 1,2 4` ou `node test-rec.js 'ord=r3&tip=66.55&side=1' 0 6 SAIDA.mp4`.
- Fazer uma tomada: `python3 acting.py takes`; `gen r3 0 4` … `gen r3 3 4` (4 processos com `TH=1`, 3 GB cada um: 1 quadro por segundo); `tex r3 0 4` …; `poses`.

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
