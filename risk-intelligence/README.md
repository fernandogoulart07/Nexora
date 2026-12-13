# NEXORA Risk Intelligence

**Metodologia obrigatória a partir de 13/12/2026:** [METHODOLOGY_V3.md](METHODOLOGY_V3.md). Ler antes de qualquer pesquisa ou atualização. A regra já vale para agentes; a integração automática ainda depende de implementação e testes.

Versão inicial 0.1.0 — política obrigatória para novas pesquisas, módulo experimental ainda não ligado ao Bubble Map nem à API. Qualidade acima de quantidade: zero tokens é um resultado válido. Não existe market cap mínimo eliminatório: US$ 10K recém-lançado pode ser elegível; US$ 10K após colapso não.

## Arquivos
- policy.json: parâmetros provisórios, editáveis e versionados.
- filter.mjs: avaliador puro, sem rede, com decisões APPROVED / QUARANTINE / REJECTED e códigos de motivo.
- filter.test.mjs: cenários sintéticos de regressão; executar `node --test risk-intelligence/filter.test.mjs`.
- patterns.md: biblioteca de risco e critérios de investigação.
- data/historical-seed.json: observações históricas do mapa, não rótulos de fraude.
- data/README.md: esquema e processo de evolução do banco.
- identity-config.json, wallet-labels.mjs, convergence.mjs, identity.test.mjs: identidade das carteiras (SMART MONEY, WHALE,
  INFLUENCER, FOMO) e convergência por pessoas. Ver WALLET_LABELS_FOMO.md (V0.2). Desligado na produção (chave
  `identidade_wallets`). Todos os testes: `node --test risk-intelligence/*.test.mjs`.

## Contrato de integração
1. Descobrir candidatos por rede + contrato real. Validar ERC-20/identidade e pares com RPC e provedores; não deduplicar por ticker. Pool é entidade distinta, inclusive IDs de Uniswap v4.
2. Enriquecer com preços históricos validados, liquidez total executável e cotações reais de entrada/saída, idade, contrato, insiders, financiamento e compras efetivas de smart wallets. Dados ausentes não equivalem a zero nem a ausência de risco.
3. Passar cada candidato enriquecido em evaluateToken. Apenas APPROVED pode ir ao ranking; Nexora Score não supera veto. QUARANTINE fica fora do mapa até nova evidência. REJECTED fica fora; rug/honeypot/identidade fraudulenta confirmados entram em bloqueio persistente por rede+contrato.
4. Reavaliar a cada atualização do feed quando houver API em tempo real. Remover sinal reprovado imediatamente após validação; preservar histórico, registrar mudança de estado e motivo. Não reintroduzir bloqueio permanente sem revisão documentada.
5. Registrar primeiro sinal imutável, preço executável, horário, capitalização e liquidez; medir 5m, 15m, 1h, 6h, 12h, 24h, 48h, 7d, 30d, MFE/MAE, atingimento 2x/3x/4x/5x e retornos líquidos de custos. Não usar dados futuros na decisão histórica.
6. Não publicar até validar em replay temporal e modo sombra. Nenhum retorno é garantido.

## Decisões
A capitalização é classificação, não veto. Caso supply circulante não seja verificável, usar FDV explicitamente rotulado como proxy. Limites de liquidez, slippage, idade de dados e timing são hipóteses iniciais, a calibrar por rede/DEX e tamanho de ordem. Uma única wallet forte ou um token já valorizado pode ser acompanhado em quarentena, sem forçar entrada. Pico deve ser robusto (não wick isolado). Volume/liquidez alto e presença de cabala são alertas, não provas automáticas de fraude.

Para Claude e demais agentes: antes de qualquer nova pesquisa de tokens, ler esta pasta, aplicar a política, produzir lista de aprovados e relatório de motivos dos demais. Nunca relaxar regras só para preencher o mapa. Não modificar a produção sem testes e aprovação.
