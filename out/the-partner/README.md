# THE PARTNER (23/12/2026)

Gravado a pedido do dono em 23/12/2026: "aprimore as animacoes da mandy ao maximo, depois comece os 2 proximos casos".

Animação do caso 005 da Mandy detetive, **O Sócio**. Pedido do dono: "nesse voce vai criar a silhueta do lobo com os olhos vermelhos para fazer referencia ao filme poderoso chefao". 76 s, 1920×1080, 60 quadros
por segundo, em inglês. `The-Partner-en.mp4`. Sem link e sem o nome do projeto. A referência é o clima (gabinete escuro, persiana, poltrona, valsa); nada foi copiado do filme: nem imagem, nem letreiro, nem música.

**História:** continua THE BOSS, que terminava com a poltrona vazia ("just a wallet"). Chove; um relâmpago mostra duas orelhas atrás do encosto. A cada raio, um lançamento do Chefão em que a mesma segunda carteira
comprou segundos depois, e a silhueta mais perto. Ela aparece nos olhos da Mandy, com dois pontos vermelhos. Na mesa, uma pata e uma luva empurram moedas para a mesma carteira. As luzes caem e o lobo
abre os olhos. Três cartas: três devs que entregaram o pacote inteiro a ele. "It makes me feel a little dangerous. In a friendly way." No letreiro da rua, alguém ainda olha.

**Fatos (lidos na blockchain em 23/12/2026 22:36 UTC, `case.json`):** o Chefão `0xe0e2…b81b`, 52 tokens; o sócio `0xfa02…12dd`, em 20 lançamentos, 17 deles do Chefão. Compras depois do lançamento:
$BANZUKE `0x63a8…3109` 38 s, $SWORN `0xc953…67ee` 48 s, $HOODBASKET `0xa51e…7e8f` 50 s, $PONTE `0xca44…0be1` 79 s. $WEDSET `0x2f01…5f60`: 0,03243 ETH do sócio e, 23 s depois, 0,02126 ETH do Chefão chegaram a
`0xab93…0c29`, que mandou os 0,05369 ETH ao dev 236 s antes do lançamento. Três devs mandaram ao sócio todo o pacote deles: $MOAT `0xaded…71a4` (vendido em 7 s), $H `0x2192…55cf` (6 s) e $HALM
`0x005e…2976` (35 s). **Se é a mesma pessoa, a blockchain não diz**, e o filme repete isso.

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`).

## O que melhorou em relação a THE REPEAT OFFENDER
- **Ela conta em três tempos:** primeiro ouve a valsa de olhos fechados, depois conta a história quase sem se mexer e a câmera entra nos olhos no instante em que o vermelho aparece neles, e por fim sabe quem está
  atrás dela e pisca para nós, não para ele. Atuação da décima versão (`../mandy-kit/`), partitura em `acting.py`.
- **O lobo:** `wolf.py` esculpe a cabeça e faz crescer o pelo, fio por fio; `wolf.js` move as orelhas, a cabeça e os olhos. Contra a luz ele é só contorno: aparecem a borda do pelo e dois olhos.
- **As patas:** a mão do filme anterior com 26 mil fios e cinco garras.
- **Quem está na janela aparece nos olhos dela:** persiana, silhueta e os dois pontos vermelhos, pequenos e curvos na íris.
- **Relâmpago:** a janela inteira vira a luz da cena, com chuva no vidro e a sombra da persiana na sala.
- **Música:** uma valsa em ré menor, 90 por minuto, escrita em **cânone**: uma voz canta e, um compasso depois, outra mais escura canta exatamente a mesma coisa. É o caso. Quando se vê quem é, as duas passam a
  andar juntas. O Chefão tem as cinco notas graves dele, as de THE BOSS.

## Como é feito
Os mesmos arquivos de `../clean-hands/`, mais: `wolf.py` + `wolf.js` (o lobo e as patas), `den.js` (janela, relâmpago, poltrona, moedas, cartas) e `boss_props.js` (carteira e ficha de THE BOSS).

Ruídos novos, feitos com o mesmo motor dos do site: trovão perto e longe, rosnado, garras na madeira e a persiana que gira. O resto são os do site e do MANDY FILES.

## Gravar de novo
Igual a `../clean-hands/README.md`, com `python3 wolf.py` antes do `build.sh`; o rosto, como em `../mandy-kit/README.md` (tomadas `r1` a `r3`).
