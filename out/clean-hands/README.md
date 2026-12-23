# CLEAN HANDS (23/12/2026)

Animação do caso 004 da Mandy detetive, **Mãos Limpas**. Pedido do dono: "quero o maos limpas primeiro, depois o reincidente e por ultimo o socio". 72 s, 1920×1080, 60 quadros por segundo, em
inglês. `Clean-Hands-en.mp4`. Sem link e sem o nome do projeto.

**Corrigido em 23/12/2026** (o dono: "as maos ficaram ao contrario"): a mão direita e a esquerda estavam trocadas em todas as cenas. Agora, palmas na mesa, os polegares apontam um para o outro. A regra está em
`../mandy-kit/README.md`. Duas legendas mudaram de lugar porque a mão certa passava por baixo delas.

**História:** duas luvas brancas numa luz de abajur. "The dev never sold": as mãos do dev têm 13 fichas, e depois nenhuma, sem uma venda. Atrás delas, a sombra de onze outras mãos. A luz cai, a
Mandy acende a lanterna e, numa tomada só, dá a volta na mesa: cada mão se vira e mostra a palma. Cinco têm tinta vermelha (venderam); seis, não. "He spread tokens to other wallets, and they
sold." Fecha com a conta, a pergunta WHOSE HANDS? THE CHAIN DOES NOT SAY e a piscadela dela.

**Fatos (lidos na blockchain em 23/12/2026 13:52 UTC, `case.json`):** $SHAREHOLDER `0x42e4…9da1` (Robinhood Chain), dev `0xaa5e…c7e0`. Lançado em 22/12 04:29:43 UTC, com 0,2529 ETH por 13% da oferta.
O dev passou os 13% para 11 endereços: dez carteiras nos primeiros 4 min 32 s e um contrato com 1 h 47 min. Vendas do dev: 0; ele segura 0%. Cinco das onze venderam (6,9173 ETH); as seis que nunca
venderam seguram 8%. De quem são as carteiras não se sabe, e o filme diz isso.

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`). A cota da ElevenLabs volta por volta de 03/01/2027.

## O que melhorou em relação a THE SUSPECT e ao filme MANDY FILES
- **Mãos de verdade:** `hand.py` esculpe a mão e os dedos dobram junta por junta; as luvas são de malha de algodão, com o ponto, a costura e o punho. Nenhuma mão é uma peça parada.
- **Gente em volta da mesa:** `bust.py` esculpe os homens de terno (ombros, lapela, gola, gravata, chapéu). Só aparecem onde a luz alcança.
- **Os olhos dela respondem à luz:** a pupila abre no escuro e fecha quando a lanterna acende, e o vidro da lanterna aparece na íris.
- **Uma tomada só:** a volta da lanterna pela mesa inteira não tem corte.
- **Música:** ragtime de ponta de pé em mi menor, 100 por minuto: clarineta, fagote, harpa, bongôs e estalos de dedos. Cada mão que vira tem o acorde dela: metais quando é vermelha, um sino quando é limpa.

## Como é feito
`film.js` = `film_head.js` + `film_tail.js` + `film_scenes.js` (`bash build.sh`). Rosto: `acting.py`, `face.py`, `lids.py`, `iris.py`. Formas: `hand.py`, `bust.py`, `shapes.py` → `.bin`/`.json`; `hands.js` veste
as mãos e as pessoas. Som: `score.py` + `band.py` (instrumentos livres), `fx.js` (ruídos), `mix.py`.

Ruídos novos, feitos com o mesmo motor dos do site: dedos tamborilando, ficha de barro, luva de algodão que vira, tinta molhada e as juntas de uma mão de latão. O resto são os do site e do MANDY FILES.

## Gravar de novo
Mesmas pastas do THE BOSS (`NXV_MODELS`, `NXV_BAND`, `NXV_WORK`).
```
python3 face.py gen r1 0 2 (e 1 2; r2 a r4); python3 face.py tex r1 0 4 (idem); python3 iris.py …      # iris.json já está pronto
python3 hand.py; python3 bust.py; python3 shapes.py; bash build.sh; node info.js
python3 score.py; node fx.js; python3 mix.py
node rec.js preview 15,24.9 4       # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # pedaços (CUT em rec.js); nunca o mesmo pedaço em dois processos
node rec.js join
```
