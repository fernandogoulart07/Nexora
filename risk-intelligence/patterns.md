# Biblioteca de padrões (V0.1)

| ID | Padrão | Evidência necessária | Tratamento |
|---|---|---|---|
| R01 | Rug de liquidez | eventos de retirada, beneficiário, ausência de migração legítima | rejeitar se confirmado |
| R02 | Honeypot | simulação de venda e permissões | rejeitar se confirmado |
| R03 | Mint abusivo | eventos de supply e autorização | rejeitar se confirmado |
| R04 | Taxas ou blacklist abusivas | simulação e mudança de parâmetros | rejeitar se confirmado |
| R05 | Deployer reincidente | vínculo on-chain e incidentes comprovados | quarentena até revisão |
| R06 | Lock falso | locker, proprietário, prazo e custódia | investigar |
| R07 | Admin perigoso | proxy, upgrade, mint, pause, blacklist, owner | quarentena |
| R08 | Insider distribuindo | vendas líquidas e posições vinculadas | quarentena |
| R09 | Supply concentrado | top holders excluindo LP, burn e custódia verificada | quarentena |
| R10 | Financiamento comum | grafo de funding, evitar falsos vínculos via CEX | investigar |
| R11 | Cabala/bundle | sincronia, origem, valores, participação no volume | quarentena se domina |
| R12 | Wash trading | ciclos, contrapartes, fluxos líquidos | rejeitar se confirmado |
| R13 | Volume/liquidez elevado | trades únicos, concentração, janelas e profundidade | quarentena |
| R14 | Pump seguido de dump | trajetória validada, vendas e drawdown | quarentena/rejeição |
| R15 | Queda extrema | drawdown robusto e preço atual | rejeitar >=80%, crítico >=90% |
| R16 | Mercado morto | ausência de demanda orgânica e cotação executável | quarentena/rejeição conforme liquidez |
| R17 | Smart money saindo | fluxo líquido, vendas e saldo real | suspender |
| R18 | Airdrop falso sinal | distinguir transferências de swaps pagos | invalidar entrada |
| R19 | Clone/identidade falsa | rede+contrato, bytecode, fontes e token oficial | rejeitar identidade falsa |
| R20 | Pool confundida com token | token0/token1 ou metadados v4 e ERC20 | rejeitar identidade inválida |

Não rotular como fraude por queda, baixo FDV, volume alto ou bytecode compartilhado isoladamente. Registrar fonte, timestamp, tx hashes, confiança e hipótese alternativa. Padrões não confirmados ficam como observações. Incluir casos saudáveis e falsos positivos; separar treino/teste temporalmente e por deployer para evitar vazamento.
