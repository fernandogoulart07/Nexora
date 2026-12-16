# Backend da Mandy no Nexora

O terminal mantém as respostas predefinidas e as gravações em português e inglês. As buscas consultam o mapa histórico, o DexScreener, o GeckoTerminal ou os RPCs públicos. Se o servidor não alcançar essas fontes, o navegador pode consultá-las diretamente. A consulta conserva a rede e o contrato de cada resultado. Os ativos buscados entram na fila para revisão.

## Ativação do Haiku

No painel Cloudflare, abra o Worker `nexora-mandy-api` e adicione `ANTHROPIC_API_KEY` como segredo em **Settings → Variables and Secrets**. Use uma chave da Claude Console. A API opera com as buscas e as respostas de reserva enquanto o segredo estiver ausente.

O Worker usa `claude-haiku-5-5` somente quando o motor local não resolveu uma pergunta sobre o Nexora. Cada chamada usa uma pergunta de até 160 caracteres, sem histórico do visitante, até 144 tokens de saída e timeout de 6,5 segundos. O limite global é 100 chamadas por dia UTC. Uma chamada que falha ocupa uma vaga e termina na resposta local. As buscas externas têm limite de 1.500 consultas por dia UTC. Depois desse limite o sistema ainda registra as buscas recebidas para revisão. A API também aplica um limite de 12 solicitações por minuto, por visitante e localidade da Cloudflare.

## Fila de avaliação

O banco D1 `nexora-mandy-searches` conserva os termos normalizados, as redes, os endereços públicos, os horários e os resultados das buscas. A consulta lista os pendentes ordenados pelo interesse e pela atualização mais recente.

```sql
SELECT kind, chain, identifier, search_count, last_outcome, last_seen_ms
FROM mandy_pending_review
ORDER BY search_count DESC, last_seen_ms DESC
LIMIT 100;
```

As permissões da conta Cloudflare protegem essa fila. Para uma primeira publicação em outra conta, aplique `schema.sql` a um banco D1 e configure o binding e a origem desse site. Para atualizar o Worker atual, execute `npx wrangler deploy --config scripts/mandy_backend/wrangler.jsonc` na raiz. O site estático segue seu deploy usual pelo GitHub.
