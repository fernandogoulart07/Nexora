# THE SUSPECT (23/12/2026)

Quarta animação da Mandy detetive. Pedido do dono: "faça um da Mandy investigando ela mesma sem saber… começar dizendo que o dev fez uma transação de x% (transação que mandei para o
0x00...dead)… durante a investigação vai revelando que ela está olhando o caso dela mesma, porém a mesma se defende mostrando que o dev queimou os tokens". 74 s, 1920×1080, 60 quadros por
segundo, em inglês. `The-Suspect-en.mp4`. Aqui o token $NEXORA aparece, porque o caso é ele; não há link.

**História:** na câmara escura, a Mandy revela a foto do suspeito enquanto investiga um dev que esvaziou a carteira num movimento só. A taça, a luva e o chapéu são dela; na foto surgem a fita, o
batom e o rosto. "Honestly? Yes." No interrogatório a placa diz o nome do token. A defesa: o corredor até `0x000…dEaD`, a fornalha, o livro com zero vendas. INOCENTADA, com a piscadela.

**Fatos (lidos na blockchain em 23/12/2026 02:21 UTC, `case.json`):** $NEXORA `0xe3dc…7fd6` (Robinhood Chain), dev `0xc7cc…20c5`. Lançou em 17/12 16:59 UTC ficando com 1,86% e comprou mais 7 vezes
(0,16 + 0,58 + 0,70 + 0,49 + 0,16 + 0,05 + 0,14) = 4,15%. Em 22/12 23:23:12 UTC mandou todos os 41.546.707 para `0x…dEaD` (tx `0xa30cd860…3b6ccb`). Vendas: 0. Outras carteiras que receberam: 0.
O filme diz "vendeu 0" e "queimou 4,15%"; não promete nada sobre o futuro.

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`); "That ribbon.", "That lipstick." e "Oh." são pensamentos dela, só escritos. A cota da ElevenLabs volta por volta de 03/01/2027.

## O que melhorou em relação a THE MUSIC BOX
- **A foto que se revela:** a imagem é a própria Mandy em 3D, filmada antes (`photo.py`), e aparece por partes no papel molhado: silhueta, fita, batom, olhos. Ondas, gotas e reflexo na água.
- **O que ela vê está no olho dela:** a fotografia na bandeja aparece refletida, pequena e curva, na íris; diante da fornalha, o fogo.
- **Luz:** três climas no mesmo filme: luz vermelha de laboratório com o brilho da água mexendo no rosto, interrogatório com lâmpada na cara, e a fornalha tremendo.
- **Cenários novos:** câmara escura, parede de cofres, corredor de 40 portas (os 40 algarismos do endereço de queima), fornalha, parede de altura, livro-caixa.
- **Música:** um tango em ré menor, 120 por minuto (1 compasso = 2 s de filme), com bandoneon, cordas, piano e metais gravados de verdade. O tema é o das cinco notas que fecham todos os filmes; quando ela é
  inocentada, ele aparece em maior pela primeira vez.
- **Encerramento da série:** MANDY FILES visto primeiro na poça.

## Como é feito
Os mesmos arquivos de `../the-music-box/`, mais: `sets.js` (cenários), `stills.html` + `stills.js` + `photo.py` → `img/` (a foto e as três provas), `lab.html` + `lab.js` (bancada de teste dos cenários).

Ruídos novos, feitos com o mesmo motor dos do site: gota e folha na água, lâmpada de flash antiga, cofre de aço, interruptor, corrida entre portas, trinco de ferro, fornalha, caneta. O resto são os do site e
do MANDY FILES.

## Gravar de novo
Mesmas pastas do THE BOSS (`NXV_MODELS`, `NXV_BAND`, `NXV_WORK`) e `pip install scikit-image`.
```
python3 face.py gen r1 0 2 (e 1 2; r2 a r6); python3 face.py tex r1 0 4 (idem); python3 iris.py r3 .280 .463 .029 60:.281,.457 100:.291,.418 112:.32,.375 130:.365,.320 170:.337,.352 178:.329,.358 184:.320,.394 192:.320,.390 200:.318,.371 210:.352,.352 240:.392,.349
python3 iris.py r5 .332 .502 .0195 30:.367,.475 40:.368,.467 48:.348,.467 54:.362,.466 60:.400,.463 90:.385,.4785 120:.412,.445 160:.408,.447 200:.391,.459 235:.359,.475 240:.357,.476
python3 photo.py; python3 shapes.py; bash build.sh; node info.js
python3 score.py; node fx.js; python3 mix.py
node rec.js preview 15,24.9 4       # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # pedaços (CUT em rec.js); nunca o mesmo pedaço em dois processos
node rec.js join
```
