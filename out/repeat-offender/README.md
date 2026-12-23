# THE REPEAT OFFENDER (23/12/2026)

Gravado a pedido do dono em 23/12/2026: "aprimore as animacoes da mandy ao maximo, depois comece os 2 proximos casos".

Animação do caso 003 da Mandy detetive, **O Reincidente**. 71,7 s, 1920×1080, 60 quadros por segundo, em inglês. `Repeat-Offender-en.mp4`. Sem link e sem o nome do projeto.

**História:** um caça-níqueis antigo. A moeda entra, as lâmpadas acendem, a alavanca desce e as três rodas dizem o token, quanto o dev levou e em quantos segundos vendeu tudo. De novo, e de novo, 25 vezes em sete dias, sempre o mesmo resultado, cada vez mais
depressa. A Mandy joga com a mesma carteira e as rodas giram nos olhos dela. Na bandeja, o que entrou e o que voltou. Três nomes quase iguais em 71 segundos. O recibo sai com os 25 nomes e o que ficou:
nenhum. Ela pisca, toca o chapéu e a máquina se apaga.

**Fatos (lidos na blockchain em 23/12/2026 22:19 UTC, `case.json`):** carteira `0xdf22…4669` (Robinhood Chain), 25 lançamentos de 15/12 21:41 a 22/12 22:58 UTC; vendeu 100% de cada um; hoje segura 0 deles.
Pagou 5,0322 ETH e as vendas devolveram 5,3976 ETH: 19 voltaram com um pouco menos, 6 com mais. 17 foram vendidos em até 30 s; o mais rápido, em 5 s ($TENEV); o do meio, 25 s; o mais lento, 246 s
($Donut). $TENEV, $Tenv e $Tenev saíram em 71 s. Gás e outras carteiras não entram na conta: não dizer quanto ele ganhou.

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`).

## O que melhorou em relação a CLEAN HANDS
- **A Mandy atua:** primeira aparição da décima versão (`../mandy-kit/README.md`, "O que melhorou na atuação"): a fala mexe o rosto inteiro, os olhos giram de verdade, o cabelo e o chapéu têm peso, ela respira.
- **A despedida:** pisca, toca a aba com dois dedos e o estalo do pulso apaga a máquina, no mesmo compasso em que a banda morre (`gestures.js`, instante `TIP`).
- **Batom com volume e brilho**, o mesmo vermelho em todos os quadros.
- **Uma máquina inteira que funciona:** `slot.js` tem rodas, alavanca, mola, lâmpadas, bandeja, moedas com relevo e impressora; cada parada das rodas é calculada e cai na batida.
- **As rodas nos olhos dela:** a íris mostra as três rodas girando e parando.
- **Mais moeda na tela:** a chuva de moedas na bandeja tem peso, quica e assenta.
- **Música:** swing de big band em dó menor, 144 por minuto, com um piano de saloon. Um refrão só, que volta meio tom acima a cada vez: o caso contado em música. Quando ela puxa a tomada, a banda morre junto
  com a máquina.

## Como é feito
Os mesmos arquivos de `../clean-hands/`, com o rosto do `../mandy-kit/` (`acting.py` é a partitura; `perform.py`, `move.py`, `eyes.py`), mais `slot.js` (a máquina) e `gestures.js` (a mão no chapéu).

Ruídos novos, feitos com o mesmo motor dos do site: moeda que gira e assenta, moeda na fenda e na bandeja, lâmpada que acende, zumbido da máquina, catraca da alavanca, mola, roda que corre e que para,
campainha, impressora do recibo e a tomada puxada. O resto são os do site e do MANDY FILES.

## Gravar de novo
Igual a `../clean-hands/README.md`; o rosto, como em `../mandy-kit/README.md` (`python3 acting.py takes`, `gen`, `tex`, `poses`, tomadas `r1` a `r4`).
