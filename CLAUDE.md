# NEXORA: tarefas para quando o servidor estiver pronto

> Documento de referência para o Claude (e para o dono do projeto) nas próximas sessões.
> Este arquivo é o `CLAUDE.md` do repositório e é lido automaticamente no início de cada sessão.
> Ele está no `.vercelignore` e não fica público no site.
> O dono do projeto fala português: responda sempre em português.
> Última atualização: 01/12/2026

---

## 1. Estado atual (o que já existe)

| Item | Situação |
|---|---|
| Site | Raiz do repositório (`index.html`, `assets/`, `og.jpg`): v0.5.2 com as 50 wallets reais no lugar das 10 de demonstração. Estático, sem servidor. Os dados estão embutidos no `index.html` (listas `ee`, `te`, `ne`). |
| Lista principal | `data/nexora_wallets.json` / `.csv`: 50 wallets da BNB **sem cabala** |
| Reserva | `data/nexora_reserve.json`: wallets limpas que ficaram fora só pelo limite por token (candidatas da rotação) |
| Pacote de cabalas | `data/nexora_cabals.json` / `.csv`: 210 grupos, 2.912 wallets, com a **principal** de cada grupo marcada |
| Tokens no site | 7 tokens da BNB em que as 50 wallets compraram: 闪身步, 雪球2027, Pine Drama, Pikachu, JAGENT, DSH, SpaceXSI |
| Repositório GitHub | `fernandogoulart07/nexora`, branch `main` |
| Dados | Snapshot de 01/12/2026, feito com RPC público gratuito (só BNB). Não atualiza sozinho. |

---

## 2. Pré-requisitos (você faz)

- [x] Criar o repositório **`nexora`**
- [ ] Apagar `wojack` e `Dromedary` (Settings → Danger Zone), se ainda quiser
- [ ] Conectar o repositório na **Vercel**, para cada commit publicar o site sozinho
- [ ] Criar contas e me passar as chaves pelo formulário seguro (nunca pelo chat):
  - [ ] **Alchemy** ou **QuickNode**: dados das redes EVM e webhooks de transações
  - [ ] **Helius**: dados da Solana
  - [ ] **Supabase**: banco de dados e atualização ao vivo no site
  - [ ] (opcional) **Etherscan API v2**: histórico de transações das redes EVM

---

## 3. Tarefas (eu faço quando o servidor existir)

### Fase A: colocar o projeto no ar
- [x] Subir a v0.5.2 + as 50 wallets para o repositório
- [x] Adicionar `CLAUDE.md` (este arquivo), `.vercelignore`, `data/` e `scripts/`
- [ ] Confirmar o deploy na Vercel (framework "Other", sem build, diretório raiz `/`)

### Fase B: backend e banco de dados
- [ ] Criar as tabelas no Supabase: `wallets`, `tokens`, `holdings`, `trades`, `cabals`, `cabal_members`, `scan_candidates`, `rotation_log`
- [ ] Endpoint de webhook na Vercel (`/api/webhook`) que recebe as transações do provedor, interpreta compra/venda e grava no banco
- [ ] Atualização ao vivo: o site recebe as mudanças do Supabase sem recarregar a página
- [ ] Trocar os dados fixos do `index.html` (listas `ee`, `te`, `ne`) por leitura da API/banco

### Fase C: redes (foco em EVM)
- [ ] **BNB Chain**: já é a base atual
- [ ] **Base**
- [ ] **Ethereum**: o RPC público falhou, precisa de provedor pago
- [ ] **Robinhood Chain** e **Elysium**: verificar suporte do provedor. Se não houver, ler direto do RPC da rede a cada 1 ou 2 minutos.
- [ ] **Solana**: endereços próprios, via Helius
- Lembrete: nas redes EVM o mesmo endereço vale em todas, então uma wallet é vigiada em todas as redes de uma vez.

### Fase D: scan de wallet real
- [ ] Trocar o scan **simulado** da Mandy (cole um endereço → score) pelo cálculo real com as regras da seção 4
- [ ] Trocar também o scan simulado de **token** (CA)
- [ ] Wallet escaneada com score alto entra na fila de candidatas (seção 5)

### Fase E: rotação diária da lista principal (seção 5)
- [ ] Tarefa agendada (Vercel Cron) todo dia às **00:00 de Brasília** (03:00 UTC)
- [ ] Registrar cada troca em `rotation_log` e mostrar em **Recent Network Signals**
- [ ] Trocar "Last sync" por "Next rotation" (contagem regressiva)

### Fase F: página de cabalas
- [ ] Nova página listando os grupos de `nexora_cabals.json`, com a **wallet principal** em destaque
- [ ] Cada grupo mostra o tipo, o token, o tamanho, o padrão, os totais e a lista de membros
- [ ] O detector de cabalas roda de novo a cada atualização de dados

### Fase G: tokens
- [ ] Você manda o **CA** no chat → eu adiciono o token
- [ ] O score do token é calculado pelas wallets que estão segurando ele (seção 4)

### Fase H: tirar o que ainda é demonstração
- [ ] Gráfico **Accumulation Timeline** (barras aleatórias) → acumulação real por dia
- [ ] Linhas pequenas de histórico (aleatórias) → histórico real
- [ ] Números decorativos das laterais (28.436 wallets, 4.928 nodes…) → números reais ou retirar
- [ ] Voz da Mandy: as falas gravadas são dos dados antigos, então gravar falas novas ou usar voz gerada na hora
- [ ] Campos que hoje viraram "Best trade" e "Transactions" podem voltar a ser **Win rate** e **Wallet age** quando houver histórico completo

### Fase I: melhorar os dados
- [ ] Analisar mais tokens e mais redes para achar wallets que acertam em **vários** tokens (hoje cada wallet tem só 1 token)
- [ ] Ativar a detecção de **cabala entre tokens** (wallets que entram juntas em lançamentos diferentes)
- [ ] PnL pelo preço exato de cada transação, e não pelo preço por hora
- [ ] Verificar golpes: honeypot, liquidez falsa, clones (muitos "vencedores" da Base eram golpe)

---

## 4. Regras de negócio

### Pontos da wallet
- Base: **% de PnL**. Valem mais **lucros grandes em tokens recém-lançados**.
- **Quanto mais barato o token na entrada, maior o potencial**, então entrada com FDV baixo ganha bônus.
- **Peso relativo:** o tamanho da posição conta, e US$ 50 vale menos que US$ 50 mil.
- **Mínimo de US$ 20.** Ignorar airdrop e poeira.
- **Quanto mais cedo a entrada, melhor.** Mas se várias wallets boas seguram um token há muito tempo, isso também é sinal.
- Excluir robôs (mais de 100 trades num token ou mais de 30 mil transações) e contratos.
- Fórmula atual: `log2(múltiplo) × tamanho da posição × (0,5 + bônus de entrada cedo) × bônus de token barato`, multiplicada por um bônus quando a wallet acerta em vários tokens.

### Score do token
- Soma ponderada dos pontos das wallets que **estão segurando** o token. Wallets com mais pontos pesam mais.
- A quantidade de wallets sozinha não define o ranking.

### Cabalas
- **Nunca aparecem na lista principal.** Vão para a página de cabalas.
- Tipos detectados:
  - **Mesmo padrão:** 4 ou mais wallets com as mesmas compras e vendas e valor parecido no mesmo token.
  - **Impressão digital:** número de transações quase igual e entrada no mesmo período. Inclui duplas e trios que entram no mesmo minuto com o mesmo valor.
  - **Sniper de lançamento:** carteiras novas (menos de 50 transações) comprando nos primeiros 6 minutos.
  - **Fazenda de carteiras novas:** carteiras com até 20 transações fazendo compras do mesmo tamanho na mesma hora.
  - **Entre tokens:** 3 ou mais wallets que entram juntas (até 120 s de diferença) em 2 ou mais tokens.
- Cada grupo tem uma **wallet principal**: a de mais pontos.

### Página inicial
- Exatamente **50 wallets**, todas sem cabala.
- Hoje há um limite de 12 wallets por token, para a lista não ficar concentrada num token só.

---

## 5. Rotação diária (regra que você definiu)

- O site **precisa estar sempre mudando**, mas durante **24 horas** a lista fica igual.
- Quando alguém **escaneia uma wallet** e ela tem **score alto**, ela vira **candidata**.
- Na virada do dia (**00:00 de Brasília**), as melhores candidatas **substituem as wallets mais fracas** da lista. Exemplo: sai a nº 49 e entra a escaneada.
- Condições para a candidata entrar:
  - score real maior que o da wallet que ela substitui;
  - passar nos filtros: não ser cabala, nem robô, nem contrato, e ter compras de pelo menos US$ 20.
- Também entram na rotação as wallets da **reserva**: boas, sem cabala, mas que ficaram fora só pelo limite por token. Assim a lista muda mesmo nos dias sem scans.
- Toda troca fica registrada e aparece nos sinais do site: "0xABCD… entrou no Top 50 no lugar de 0x1234… (score 64 → 79)".

### Decisões que faltam (me responda quando for implementar)
- [ ] Quantas trocas no máximo por dia? (sugestão: até 5)
- [ ] O que é "score alto" para virar candidata? (sugestão: maior que o da nº 40 da lista)
- [ ] Quais posições podem ser trocadas? (sugestão: as 10 últimas, nº 41 a 50)
- [ ] Manter o limite por token na rotação? (sugestão: limite flexível de 15 por token)
- [ ] Uma wallet que saiu pode voltar? Depois de quantos dias?

---

## 6. Como fazer atualizações

- Toda mudança vira um **commit** no repositório, e a Vercel publica sozinha.
- Para mudanças, me mande o pedido no chat ou um zip novo. Eu sincronizo os arquivos (apagando os que saíram da pasta `assets/`, porque os nomes têm código de versão), faço o commit e dou push.
- Tokens novos: mande o **CA** no chat.

---

## 7. Estrutura do repositório

```
index.html, assets/, og.jpg, LEIA-ME.txt   → o site (servido pela Vercel)
data/                                     → listas geradas pela análise (não públicas)
scripts/pipeline/                         → análise on-chain usada para achar as wallets
scripts/build_site.py                     → injeta data/nexora_wallets.json no index.html
CLAUDE.md                                 → este arquivo
```

### Como a análise foi feita (`scripts/pipeline/`, rodar dentro dessa pasta)
1. `winners.py`: busca no GeckoTerminal os tokens recentes (até 75 dias) que subiram muito → `winners.json`
2. `fetch.py`: acha a primeira transferência real de cada token e baixa 3 dias de transferências via RPC público (limite de 50 mil blocos por consulta) → `raw/`
3. `analyze2.py`: compradores iniciais, PnL estimado (preço por hora do GeckoTerminal), descarta tokens manipulados → `res2.json`
4. `split.py`: pontos, detecção de cabalas, 50 sem cabala, reserva → `data/`
5. `python3 scripts/build_site.py ORIGEM/index.html index.html`: monta o site a partir de um `index.html` original da v0.5.2 (com os dados de demonstração)

Limitações conhecidas: RPC público lento e com limite; a Ethereum devolveu logs vazios no nó gratuito; datas do GeckoTerminal às vezes vêm erradas (por isso o `fetch.py` procura o início real na blockchain). No servidor, trocar por Alchemy/QuickNode.
