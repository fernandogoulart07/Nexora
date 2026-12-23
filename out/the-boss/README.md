# THE BOSS (22/12/2026)

Segunda animação da Mandy detetive, pedida pelo dono depois de EIGHTEEN SECONDS: "você vai fazer o caso do chefão com a mesma estética… aprimore
mais o modelo 3D… deixe bem fluido"; sobre a música: "não precisa usar a mesma música… cria o mesmo fluxo de trabalho para a música ficar
sincronizada". 61 s, 1920×1080, 60 quadros por segundo, em inglês. **Sem marca, sem link e sem o nome do projeto.** `The-Boss-en.mp4`.

**História:** o caso 001 do MANDY FILES, relido na blockchain em 22/12/2026 às 22:11 UTC (`case.json`): a carteira `0xe0e2…b81b`, 42 devs e 42 tokens de
15 a 22/12. O exemplo é o $RAVO (o dev recebeu 0,1427 ETH por uma carteira do meio, lançou, entregou os 3,979% que tinha e a carteira vendeu tudo 10 s depois).
Nas 42 vezes ela vendeu o pacote inteiro de uma vez: metade em até 15 s, 41 em menos de 1 minuto, a última em 67 s. Entraram ~3 ETH e saíram ~3 ETH:
ela **quase empata**, nunca dizer que lucrou. "My guess: it only needs one to run" é palpite, escrito como palpite. Endereço não é nome: o filme diz que quem
senta na cadeira é uma carteira.

**Os 42 fósforos (34,75 a 41,45 s):** cada um queima pelo tempo real que o pacote ficou na carteira, dez vezes mais rápido. O relógio é o da blockchain.

**Voz:** só falas que já estavam gravadas (`VO` em `acting.py`); a cota da ElevenLabs volta por volta de 03/01/2027.

## O que melhorou em relação a EIGHTEEN SECONDS
- **Piscada:** as duas pálpebras são desenhadas no retrato, fio de cílio por fio de cílio (`lids.py`), e fecham juntas (antes o olho esquerdo não fechava). **Piscadela:** a
  pálpebra desce, a bochecha sobe, a sobrancelha acompanha, e um brilho no outro olho cai com o triângulo da música.
- **Boca:** cada letra da fala achada no áudio (`align.py`, wav2vec2), em vez de só pelo volume.
- **Rosto:** 1024 px com poros e cílios nítidos (GFPGAN 1.4 misturado ao original).
- **Mandy em 3D:** cabelo feito de ~4.500 fios com o brilho próprio de cabelo, que balança atrasado; franja; chapéu de feltro com gotas de chuva; casaco com costura, gola virada e botões.
- **Luz:** sombras de verdade, espelho no preto laqueado, até seis chamas iluminando ao mesmo tempo, água escorrendo no vidro na frente dela.
- **Música:** instrumentos gravados de verdade no lugar do banco de sons: contrabaixo e bateria de vassourinha (Karoryfer), trompete com surdina, trombones, tuba, cordas e tímpano (VSCO 2 CE),
  sax tenor, vibrafone e Steinway (VCSL). Todos CC0. Cada foto, linha, carimbo e fósforo tem a sua nota.

## Como é feito
| Arquivo | O que faz |
|---|---|
| `face.py`, `lids.py`, `acting.py`, `align.py` | o rosto (parte de `../eighteen-seconds/face.py`): pálpebras, boca pela letra, nitidez, 60 quadros por segundo; `poses.json` leva o movimento da cabeça ao chapéu e ao cabelo |
| `gfx.js` | o motor (three.js): lâmpada com persiana, sombras, espelho, chamas, chuva no vidro, foco, desfoque de movimento, sépia que só guarda o vermelho |
| `mandy.js` | cabelo, chapéu e casaco |
| `props.js` | cadeira, carteira de couro, envelope, moeda, saco, carimbo, quadro com as 42 fotos, fósforos, balança |
| `film_head.js` + `film_tail.js` → `film.js` | cenários e cenas, na batida: 120 por minuto, um compasso = 2 s (mudar só as partes e juntar: `cat film_head.js film_tail.js > film.js`) |
| `band.py`, `score.py` | os músicos (cada nota afinada pelo que se mede na gravação) e a partitura, em dó menor; `times.json` guarda os instantes para os ruídos |
| `fx.js` | os ruídos: os do MANDY FILES e os do site, mais fósforo, sopro, moeda, couro, linha e coisas que deslizam, feitos com o mesmo motor |
| `mix.py` | a mixagem: disco no começo, silêncio quando o fósforo apaga e depois do último dos 42, volume que baixa na voz, −14 LUFS |

## Gravar de novo
`NXV_MODELS` = pasta dos modelos (LivePortrait, GFPGAN 1.4, wav2vec2-base-960h…); `NXV_BAND` = pasta com `sgossner/vsco-2-ce`, `sgossner/vcsl` e `sfzinstruments/karoryfer.*`;
`NXV_WORK` = pasta de trabalho com `three@0.188`.
```
python3 face.py poses; python3 face.py gen s1 0 2 (e 1 2; s2 a s5); python3 face.py tex s1 0 4 (idem)
python3 score.py; node fx.js; python3 mix.py
node rec.js preview 3.0,55.3 4      # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # pedaços de 2 s (CUT em rec.js), em paralelo
node rec.js join
```
Sem placa de vídeo: ~10 quadros do rosto por minuto (só um a cada dois é gerado, mais os da piscada) e ~2 s por quadro do filme.

**Cuidados (aprendidos nesta gravação):**
- Dois `rec.js part` com o mesmo pedaço ao mesmo tempo escrevem no mesmo arquivo e o vídeo sai rasgado. Dar listas sem repetição a cada um e, no fim, conferir o número de
  quadros e os erros de leitura de todos (`ffmpeg -v error -i seg/N.mp4 -f null -`).
- Cada processo guarda a versão do código de quando abriu: depois de mudar uma cena, começar outro.
- De muito perto (cena de 0:20): luz fraca (`k` .50), pele lisa (`ts` .18 em `mandy.js`) e 8 amostras de foco; com a luz das outras cenas a pele estoura e o cabelo vira tiras.
- Fumaça e brasa são desenhadas depois do cabelo (`renderOrder`), senão somem na frente dela.
- A mancha vermelha no nariz vem da luz lateral (`sd`) com pouco ângulo para trás: manter o z em −.55 ou menos.
- O filme final fica abaixo de 100 MB (limite do GitHub): `-crf 22.5`.
