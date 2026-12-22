# Red flags para os vídeos

Regra do dono (22/12/2026): a partir dos próximos vídeos, os tokens red flag de exemplo devem ser outros; os tokens bons
permanecem. Se for preciso, escanear e buscar tokens novos.

Ao usar um caso num vídeo, passe-o para "Já usados". Sempre mostrar o começo do CA: há vários tokens com o mesmo nome.

## Já usados (não repetir)
$NYSE, $HRGL, $GIPSY, $Mike, $HARAMBE, $GATE, $LAPTOP, $NEMOCHONK, $AGX, $DECLAUDE, $2 (0x2c82…bc30, sem nome no vídeo 1 de 22/12).

## Prontos para usar (lidos na blockchain em 22/12/2026, 10:23 UTC; transações em `cases.json`)

**1. A carteira por trás de 5 devs** (carteira lateral; no lugar do $HRGL)
0xe0e2…b81b recebeu de 5 devs diferentes tudo o que eles compraram no lançamento e vendeu 4 a 26 s depois de receber.
Na carteira de cada dev aparece zero venda.
| Token | CA | Fatia passada | Vendida depois de |
|---|---|---|---|
| $WEDSET | 0x2f01…5f60 | 2,31% | 26 s |
| $MOAT | 0x2f97…3c47 | 2,31% | 4 s |
| $REDINI | 0x2d0b…de5a | 1,74% | 4 s |
| $DORMX | 0xfa45…dd9c | 2,43% | 22 s |
| $TROIS | 0x561c…aaa1 | 2,87% | 14 s |

**2. 47% em 18 segundos** (o dev vendeu; no lugar do $NYSE)
$NODAL (0xe49d…7ec4): o dev pagou 1,5 ETH, saiu do lançamento com 47,03% e vendeu tudo numa transação aos 18 s.
O nome foi lançado 40 vezes em 75 min por 37 carteiras: em 32 o dev vendeu, em 27 a primeira venda veio em até 3 min.

**3. O dev em série** (no lugar do $Mike e do $HARAMBE)
0xdf22…4669 lançou 6 tokens entre 20 e 21/12 e vendeu tudo nos 6: $GOBLIN 23 s, $LONG 6 s, $hair 7 s (0xf659…86a9),
$hair 27 s (0x4265…1504), $VLADNALD 14 s, $KID 16 s. Três deles saíram em 42 segundos.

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
