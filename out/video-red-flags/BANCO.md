# Red flags para os vídeos

Regra do dono (22/12/2026): a partir dos próximos vídeos, os tokens red flag de exemplo devem ser outros; os tokens bons
permanecem. Se for preciso, escanear e buscar tokens novos.

Ao usar um caso num vídeo, passe-o para "Já usados". Sempre mostrar o começo do CA: há vários tokens com o mesmo nome.

## Já usados (não repetir)
$NYSE, $HRGL, $GIPSY, $Mike, $HARAMBE, $GATE, $LAPTOP, $NEMOCHONK, $AGX, $DECLAUDE, $2 (0x2c82…bc30, sem nome no vídeo 1 de 22/12),
$NODAL (0xe49d…7ec4, na animação EIGHTEEN SECONDS de 22/12, `out/eighteen-seconds/`).

Fatos do $NODAL, para uma continuação: o dev pagou 1,5 ETH, saiu do lançamento com 47,03% e vendeu tudo numa transação aos 18 s por
1,5 ETH (não lucrou). O nome foi lançado 40 vezes em 75 min por 37 carteiras: em 32 o dev vendeu, em 27 a primeira venda veio em até 3 min.

## Prontos para usar (lidos na blockchain em 22/12/2026; transações em `cases.json` e em `data/nexora_mandy_files.json`)

**1. O Chefão: a carteira por trás de 36 devs** (carteira lateral; no lugar do $HRGL; caso 001 do MANDY FILES)
0xe0e2…b81b, de 15 a 22/12: 36 devs, 36 tokens. 35 entregaram a ela tudo o que tinham; ela vendeu 3,8 a 58 s depois de receber.
Em 24 lançamentos o ETH saiu dela minutos antes, por uma carteira-ponte; 13 devs devolveram o troco. Ela quase empata (gastou
~2,57 ETH em lançamentos e compras, voltaram 2,55): **não dizer que ela lucrou**. Na carteira de cada dev aparece zero venda.
| Token | CA | Fatia passada | Vendida depois de |
|---|---|---|---|
| $WEDSET | 0x2f01…5f60 | 2,31% | 26 s |
| $MOAT | 0x2f97…3c47 | 2,31% | 4 s |
| $REDINI | 0x2d0b…de5a | 1,74% | 4 s |
| $DORMX | 0xfa45…dd9c | 2,43% | 22 s |
| $TROIS | 0x561c…aaa1 | 2,87% | 14 s |

**1b. O Sócio** (caso 005): 0xfa02…12dd pagou devs do Chefão ($QR e $WEDSET). No $WEDSET os dois pagaram juntos: 0,02126 + 0,03243 =
0,05369 ETH, exatamente o que o dev recebeu. Também tem 3 devs próprios ($HALM, $H e outro $MOAT). Nenhuma transferência direta de
token entre as duas carteiras foi vista: não dizer que é a mesma pessoa.

**3. O Reincidente: o dev em série** (no lugar do $Mike e do $HARAMBE; caso 003)
0xdf22…4669 lançou 22 tokens e vendeu 100% em todos os 22; a última venda de cada um saiu entre 6 s e 4 min. Exemplos: $LONG 6 s,
$hair 7 s (0xf659…86a9), $VLADNALD 14 s, $KID 16 s, $GOBLIN 23 s.

**4. O dev parece limpo, mas espalhou 13%** (atenção: token em alta)
$SHAREHOLDER (0x42e4…9da1): o dev não vendeu nada. Passou 13% da oferta para 11 endereços, 10 deles nos 4 primeiros
minutos, e um já vendeu o 1% que recebeu, aos 25 min. Os outros não tinham mexido até a leitura. FDV de ~US$ 394 mil às
10:20 UTC de 22/12. Conferir de novo no dia e dizer só o que está na blockchain.

**Placar das 36 h até 22/12 10:23 UTC (Pons):** 752 lançamentos; em 534 (71%) o dev vendeu; em 333 (44%) ele vendeu tudo em
até 3 minutos.

**Reserva** (scan do TOP 10): $QFOX (0xf695…488f) o dev controla a liquidez; $TRADEBOT (0x5bfc…1e18) o contrato pode pausar
as transferências; $COH (0xcbb5…cfe7) o dev vendeu. Falta ler os detalhes antes de usar.

## Limites
"Dev" = quem o evento da fábrica da Pons registra como criador. Venda = saiu dele numa transação com swap ou que pagou em
WETH/USDG (a regra do site). O lucro do dev não foi calculado: não dizer quanto ele ganhou.

## Buscar mais
`python3 scripts/radar/red_flags.py 36 PASTA` (~40 s) e depois `python3 scripts/radar/red_flags.py check 0xTOKEN …`
