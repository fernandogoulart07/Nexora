# Red flags para os vídeos

Regra do dono (22/12/2026): a partir dos próximos vídeos, os tokens red flag de exemplo devem ser outros; os tokens bons
permanecem. Se for preciso, escanear e buscar tokens novos.

Ao usar um caso num vídeo, passe-o para "Já usados". Sempre mostrar o começo do CA: há vários tokens com o mesmo nome.

## Já usados (não repetir)
$NYSE, $HRGL, $GIPSY, $Mike, $HARAMBE, $GATE, $LAPTOP, $NEMOCHONK, $AGX, $DECLAUDE, $2 (0x2c82…bc30, sem nome no vídeo 1 de 22/12),
$NODAL (0xe49d…7ec4, na animação EIGHTEEN SECONDS de 22/12, `out/eighteen-seconds/`), e o Chefão 0xe0e2…b81b com os 42 tokens dele, exemplo $RAVO
(animação THE BOSS de 22/12, `out/the-boss/`), e o $TA 0x6565…bf6b com a roda das 24 carteiras (volume falso; animação THE MUSIC BOX de 23/12,
`out/the-music-box/`, fatos em `case.json`). O $Rings 0x4a3c…3c2c é da mesma roda e não apareceu.
No filme MANDY FILES de 23/12 (`out/mandy-files-film/`): o Reincidente 0xdf22…4669 com os 25 tokens dele (caso 003), $SHAREHOLDER 0x42e4…9da1 (caso 004) e o Sócio 0xfa02…12dd (caso 005).
O 004 ganhou filme próprio no mesmo dia: `out/clean-hands/`. O 003 (`out/repeat-offender/`) e o 005 (`out/the-partner/`) foram montados, mas o dono mandou parar antes da gravação:
não saíram em vídeo. Fatos de 23/12 no `case.json` de cada pasta.

No filme de Natal THE NAUGHTY LIST de 24/12 (`out/the-naughty-list/`): cinco tokens da lista, o do duende e o dev da rena. Os nomes estão no `case.json` da pasta, que só entra no repositório depois de o dono postar o filme.

Fatos do $NODAL, para uma continuação: o dev pagou 1,5 ETH, saiu do lançamento com 47,03% e vendeu tudo numa transação aos 19 s por
1,5 ETH (não lucrou). (O filme diz 17,9 s: a conta era pelo número de blocos, 0,1 s cada; pelo relógio da blockchain são 19 s.) O nome foi lançado 40 vezes em 75 min por 37 carteiras: em 32 o dev vendeu, em 27 a primeira venda veio em até 3 min.

## Prontos para usar (lidos na blockchain em 22/12/2026; transações em `cases.json` e em `data/nexora_mandy_files.json`)

**1. O Chefão** (caso 001 do MANDY FILES): já saiu na animação THE BOSS. Fatos relidos em 22/12 às 22:11 UTC, para uma continuação: 0xe0e2…b81b, de 15 a 22/12,
42 devs e 42 tokens (39 nomes). Nas 42 vezes a primeira venda levou o pacote inteiro: 4 a 67 s depois de receber, metade em até 15 s, 41 em menos de 1 min. Em 29
lançamentos o ETH saiu dela por uma carteira do meio; 14 devs devolveram o troco. Ela quase empata (~3,0 ETH em lançamentos e compras, ~2,98 ETH de volta, 2 vendas em
outra moeda fora da conta): **não dizer que ela lucrou**. Continua ativa. Na carteira de cada dev aparece zero venda.

**1b. O Sócio** (caso 005; já saiu no filme MANDY FILES e em THE PARTNER, `out/the-partner/`): 0xfa02…12dd pagou devs do Chefão ($QR e $WEDSET). No $WEDSET os dois pagaram juntos: 0,02126 + 0,03243 =
0,05369 ETH, exatamente o que o dev recebeu. Também tem 3 devs próprios ($HALM, $H e outro $MOAT). Nenhuma transferência direta de
token entre as duas carteiras foi vista: não dizer que é a mesma pessoa.

**3. O Reincidente: o dev em série** (caso 003; já saiu no filme MANDY FILES e em THE REPEAT OFFENDER, `out/repeat-offender/`; em 23/12 eram 25 tokens)
0xdf22…4669 lançou 22 tokens e vendeu 100% em todos os 22; a última venda de cada um saiu entre 6 s e 4 min. Exemplos: $LONG 8 s,
$hair 7 s (0xf659…86a9), $VLADNALD 16 s, $KID 16 s, $GOBLIN 25 s.

**4. O dev parece limpo, mas espalhou 13%** (caso 004; já saiu no filme MANDY FILES; atenção: token em alta)
$SHAREHOLDER (0x42e4…9da1): o dev não vendeu nada. Passou 13% da oferta para 11 endereços, 10 deles nos 4 primeiros
minutos. Em 22/12 às 22:55 UTC cinco já tinham vendido: três até zerar (a primeira aos 28 min, a última 12,6 h depois do lançamento), uma vendeu metade e
uma vendeu 0,0035%. As outras não tinham mexido até a leitura. FDV de ~US$ 394 mil às
10:20 UTC de 22/12. Conferir de novo no dia e dizer só o que está na blockchain.

**Placar das 36 h até 22/12 10:23 UTC (Pons):** 752 lançamentos; em 534 (71%) o dev vendeu; em 333 (44%) ele vendeu tudo em
até 3 minutos.

**Para o próximo vídeo:** todos os casos prontos já saíram; buscar outros (comando no fim) ou usar a reserva.

**Reserva** (scan do TOP 10): $QFOX (0xf695…488f) o dev controla a liquidez; $TRADEBOT (0x5bfc…1e18) o contrato pode pausar
as transferências; $COH (0xcbb5…cfe7) o dev vendeu. Falta ler os detalhes antes de usar.

## Limites
"Dev" = quem o evento da fábrica da Pons registra como criador. Venda = saiu dele numa transação com swap ou que pagou em
WETH/USDG (a regra do site). O lucro do dev não foi calculado: não dizer quanto ele ganhou.

## Buscar mais
`python3 scripts/radar/red_flags.py 36 PASTA` (~40 s) e depois `python3 scripts/radar/red_flags.py check 0xTOKEN …`
