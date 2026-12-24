# TWENTY-FOUR DOORS: as novidades do site num calendário de Natal (24/12/2026)

Pedido do dono: "use a estetica after efects e use esse estilo para mostrar as atualizacoes no site, dando destaque para o mandy files / tudo com uma estetica de natal".
`NEXORA-24-Doors-en.mp4`: 40 s, 1920×1080, 60 qps, inglês, sem voz.

| Segundo | O que aparece |
|---|---|
| 0–4 | SCAMMERS GOT COAL. / YOU GET UPDATES. (os três lobos e a Mandy de gorro) |
| 4–6 | O calendário do advento cai do teto; a câmera entra na porta 1 |
| 6–9 | Porta 1: as 5 TVs do lado, com análises de verdade |
| 9–12 | Porta 2: $KERB passa no filtro e nasce verde no mapa, dentro de uma bola de vidro ("not a buy signal") |
| 12–15 | Porta 3: o mapa da carteira do dev do $AIGO, na Base, num globo de neve |
| 15–18 | Porta 4: a árvore das carteiras: 60 entraram e 45 saíram na leitura de 24/12 |
| 18–21 | Alguém bate na porta 24, a maior: MANDY FILES |
| 21–23 | O endereço próprio: `nexorapons.app/mandyfiles`, /009, /010, /011 |
| 23–33 | O escritório, as cenas dos casos 009, 010 e 011 jogando, e o dossiê inteiro |
| 33–35 | Alguns arquivos grátis; os outros com 250.000 $NEXORA na carteira |
| 35–40 | O neon na neve, MERRY CHRISTMAS e o endereço |

**Números:** `data.json` (60 e 45 vêm de `data/nexora_wallet_rotation.json`). **O site** foi gravado de verdade: `site.js` abre a página do repositório com as respostas reais da API guardadas em 24/12 (`stub.js`).

## Como é feito
1. `poll.sh` e as respostas da API guardadas em `$NXV_WORK/api`; `node site.js rec CLIP` grava cada trecho do site (`site_clips.js`).
2. `node clip.js NOME 0/4` … `3/4`: as figuras 3D (modelos de `../the-naughty-list/`), recortadas.
3. `python3 music.py`: Carol of the Bells (Leontovych, 1916, domínio público) em valsa de jazz, 180 por minuto: um compasso é um segundo e tudo cai no compasso. `node noises.js`, `python3 mix.py` (−14 LUFS).
4. `node rec.js preview 1,2,3`, `node rec.js part 0/4` … `3/4`, `node rec.js join`.

`yule.js` é a caixa de recortes de Natal: neve, pisca-pisca, pinheiros, bola de vidro, globo de neve, televisão, moldura de bengala doce, laço, calendário e a porta que abre na dobradiça.
