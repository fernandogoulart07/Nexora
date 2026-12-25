# Os vídeos da semana de 28 de dezembro (25/12/2026)

Pedido do dono: "3 vídeos estilo Apple com Natal e um com estilo Apple, Natal e Mandy Files com recortes, anunciando atualização para a semana que vem… mostre o site funcionando na prática junto às animações… após acabar os 4 vídeos você me dará um quinto vídeo que será você mesmo que fará".
Todos 1920×1080, 60 qps, −15 LUFS. Texto em inglês; o 5 em português e em inglês.

| Arquivo | O que diz | Música |
|---|---|---|
| `NEXORA-Next-Week-1-Wallets.mp4` (59 s) | A pirâmide invertida: primeiro a carteira do dev, depois os tokens, agora as wallets. E a camada nova: **o dev verificado**; token sem dev público fica marcado | Carol of the Bells; toca ao contrário quando a pirâmide vira e em tom maior quando o dev é verificado |
| `NEXORA-Next-Week-2-Lighter.mp4` (52 s) | O site mais leve: abre antes, só carrega o que a pessoa abre (os três presentes), mapas mais soltos, celular | Dança da Fada Açucarada |
| `NEXORA-Next-Week-3-Mandy.mp4` (53 s) | Mais falas (as 4 que se ouvem são gravações dela), terminal, e o papel rasga: MANDY FILES em recortes, mais gestos, gestos ligados, o modelo 3D em linhas, argila e pronto | God Rest Ye Merry, banda de jazz |
| `NEXORA-Next-Week-4-Community.mp4` (55 s) | O estudo da comunidade: 1, 9 e 90 em cada 100; usar, aprender, mostrar, construir; três perguntas. O texto está em `ESTUDO-COMUNIDADE.md` | Auld Lang Syne |
| `NEXORA-If-It-Were-Up-To-Me-pt.mp4` / `-en.mp4` (58 s) | O vídeo do Claude: um fio de luz desenha o que ele daria à NEXORA depois dos olhos (memória, voz, mãos, um espelho, um rosto, um pulso) | valsa original |
| `NEXORA-Next-Week-6-Six-More.mp4` (60 s) | As seis ideias do vídeo 5, agora como novidade da semana ("essas também serão atualizações… não se apresente como Claude e use a estética Apple"): a NEXORA já enxerga (três mapas de verdade dentro de um olho); agora lembra, fala, testa, lê a sua wallet, viaja e tem pulso | Deck the Halls: cada novidade dura uma frase da canção |
| `NEXORA-Working-On-It.mp4` (69 s) | O próximo vídeo, um só, com o que ainda não foi anunciado (o dono: "diga o estamos trabalhando nisso", sem data): cinco perguntas e a mesma resposta, *We are working on it*. O dev verificado, as wallets (a pirâmide e o mapa de verdade ficando com menos bolhas), o site mais leve, a Mandy, e a pergunta para a comunidade | Jingle Bells (Pierpont, 1857): as três luzes acendem nas três notas iguais |
| `NEXORA-See-Who-Stays.mp4` (67 s) | A atualização das wallets, para postar **depois** que ela estiver no site oficial: 164 carteiras viram 68, o ritmo de cada uma (FLASH, FAST, PATIENT) num relógio em que uma volta é uma hora, e quem ainda está dentro (no $ENCLAUS, 6 compraram e 1 ficou; no $NLV, 9 compraram e todas saíram, e a página diz isso). As telas são do site com a mudança | Original, em ré maior: o tique-taque é o compasso; semicolcheias, colcheias e notas longas para cada ritmo, e o sino toca quando o ponteiro completa a hora |

**Regras seguidas:** números do site lidos em 25/12 (1.873 carteiras lidas, 164 no mapa, 38 clipes, 502 falas por idioma); o que ainda não existe está escrito como prévia ou conceito; "aceito não é aprovado, nem sinal de compra"; nada sobre como a nota é feita. A regra 90-9-1 é do Nielsen Norman Group. No 6, o scan do $CSM é de verdade (24/12); o quadro do registro, os avisos, a wallet e os anéis são prévia, e a tela diz isso.

## Como é feito
- `core.js` (letras, janelas do site, neve, luzes, bolas, Mandy) + `paper.js` (papel recortado, só no 3) + `v1.js` … `v6.js` (cada filme; `END` em batidas de meio segundo). `film.html?v=v1` desenha qualquer instante por `__frame(t)`.
- **O site** foi gravado de verdade: `site.js` abre a página do repositório com as respostas reais da API (`stub.js`), relógio virtual (`vclock.js`) e os roteiros de `site_clips.js`.
- **O gorro da Mandy do site:** `head.py` acha a posição da cabeça em cada quadro, `hat.js` desenha o gorro 3D nela, `mandy.py` junta tudo. **A Mandy detetive de gorro:** `her.js`. **Presentes e árvore:** `xp.js`. Os três usam o MANDY KIT, que está no branch `claude/stoic-ramanujan-l9nbma` (`KIT=…`).
- **O mapa do vídeo 7:** `map7.py` lê o `index.html` e as notas e grava `data/v7.json` (as bolhas de 25/12 e as que ficam com a régua nova).
- **O vídeo 8:** `map8.py` lê o mapa de antes (no commit anterior) e o de agora; as telas (`sty`, `tok8`, `rad8`, `ask8`, `pho8`) foram gravadas com as respostas da API de 25/12, 14:42 UTC, já com os saldos (`NXV_API=…/api8 node site.js rec sty`); a Mandy sem gorro é `HAT=0 python3 mandy.py wave CLIPS`. Nada é dito sobre como a régua é feita.
- `music.py v1` … `v4`, `v5pt`, `v6`, `v7`, `v8`: arranjos próprios de canções em domínio público (as do 5 e do 8 são originais), tocados pelo FluidSynth. Efeitos: só os do site, no volume dele (`render_sfx.js`).

```
export NXV_WORK=/tmp/work KIT=…/mandy-kit CLIPS=$NXV_WORK/clips
node site.js rec zoom                          # um trecho do site → $NXV_WORK/site/zoom
node shot.js xp gifts 0/2 & node shot.js xp gifts 1/2    # presentes em 3D
python3 music.py v2                            # audio/v2.wav
node rec.js preview v2 20,40,88                # quadros por batida → $NXV_WORK/prev
JOBS=3 node rec.js all v2 saida.mp4            # ~5 min; ONLY=6,7 refaz só esses pedaços
```
Os quadros e o som não vão para o repositório. Fontes: Inter e Newsreader (OFL).
