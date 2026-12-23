# THE MUSIC BOX (23/12/2026)

Terceira animação da Mandy detetive. Pedido do dono: "busque um caso que não foi investigado e faça outro vídeo, mais uma vez, aprimorando tudo… no final
coloque algo como Mandy Files como encerramento". 73 s, 1920×1080, 60 quadros por segundo, em inglês. **Sem link e sem o nome do projeto;** só o letreiro MANDY FILES no
fim, com o número do caso (006). `The-Music-Box-en.mp4`.

**História:** volume falso. O $TA `0x6565…bf6b` (Robinhood Chain) mostrava US$ 1.025.045 negociados em 24 h (GeckoTerminal, 23/12/2026 01:18 UTC). Lido na blockchain
(`case.json`): 7.927 trocas e 695,34 ETH, e 24 carteiras fazem 99,8% disso, comprando e vendendo sempre na mesma ordem, uma compra a cada ~18 s, há 20 h. As outras 14 carteiras
somam 0,23 ETH. No fim de cada "show" (lido no $TA anterior, `0xf711…d9c0`) a liquidez sai, as carteiras mandam o que sobrou para `0x…dead`, 32,57 ETH voltam para uma
carteira (o caixa, `0x7639…fb1f`), ela paga as dançarinas e parte do dinheiro vai para quem cria o próximo. 55 tokens em 7 dias, 8 deles com o nome $TA.
Endereço não é nome: nunca dizer quem está por trás nem que alguém lucrou. Um cartaz com nome delicado ou de outro projeto mostra só o endereço (`HUSH` em `props.js`).

**A roda (35 a 42 s):** cada passo é uma troca de verdade, na ordem e com o relógio da blockchain (22/12, a partir de 18:59 UTC); cada compra e cada venda tem a sua nota.
**A queima (45,5 s):** no tempo real da blockchain, 1 bloco = 0,1 s.

**Voz:** só falas que já estavam gravadas (`VO` em `acting.py`); a cota da ElevenLabs volta por volta de 03/01/2027.

## O que melhorou em relação a THE BOSS
- **Cenário:** saiu o escritório e entrou um salão de 12 espelhos com 24 figuras de capa e máscara dançando, cada uma com o seu reflexo; lustres; espelho que quebra em cacos.
- **Mão:** luva de couro com dedos de verdade (`shapes.py`), que dá corda na caixa. Caixa de música com cilindro, pinos e pente que tocam a melodia do filme.
- **Fogo:** as capas queimam da barra para cima, com brasa, fumaça e a luz do fogo nas vizinhas.
- **Mandy:** a máscara segue a cabeça dela; bolinhas de luz de globo e sombras das dançarinas passam pelo rosto; o cenário atrás dela é o salão de verdade, fora de foco.
- **Música:** uma valsa em sol menor, 180 por minuto (1 compasso = 1 s), com orquestra gravada de verdade e a caixinha modelada nota a nota. A cada espelho que quebra some uma parte da
  orquestra; a corda acaba e a música cai de tom junto com a imagem.
- **Encerramento de série:** letreiro de neon MANDY FILES na chuva, com o nome do caso e cinco notas de trompete, para usar em todos os próximos.

## Como é feito
| Arquivo | O que faz |
|---|---|
| `face.py`, `lids.py`, `acting.py`, `align.py` | o rosto (iguais aos de `../the-boss/`, com as falas e a atuação deste filme) |
| `gfx.js` | o motor (three.js): multidões, fogo, lâmpada com sombra, espelho, cenário filmado uma vez e desfocado atrás dela |
| `shapes.py` → `shapes.json`, `shapes.bin` | a luva e as letras do neon |
| `props.js`, `mandy.js` | os objetos e a Mandy |
| `film_head.js` + `film_tail.js` + `film_scenes.js` → `bash build.sh` → `film.js` | cenários e cenas |
| `tune.py` → `tune.json`; `info.js` → `times.json` | a melodia (também gira o cilindro da caixa) e os instantes da imagem para a música e os ruídos |
| `band.py`, `score.py`, `fx.js`, `mix.py` | os músicos, a partitura, os ruídos e a mixagem (−14 LUFS) |

Ruídos novos, feitos com o mesmo motor dos do site: catraca da corda, engrenagem, seda, vidro quebrando, capa pegando fogo, porcelana no chão, neon. O resto são os do site e do MANDY FILES.

## Gravar de novo
Mesmas pastas do THE BOSS (`NXV_MODELS`, `NXV_BAND`, `NXV_WORK`) e `pip install scikit-image`.
```
python3 face.py gen m1 0 2 (e 1 2; m2 a m5); python3 face.py tex m1 0 4 (idem)
python3 tune.py; python3 shapes.py; bash build.sh; node info.js
python3 score.py; node fx.js; python3 mix.py
node rec.js preview 15,24.9 4       # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # pedaços (CUT em rec.js); nunca o mesmo pedaço em dois processos
node rec.js join
```
