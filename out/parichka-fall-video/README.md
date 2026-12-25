# Vídeo do caso 012: "DOWN, NOT DEAD" (25/12/2026)

`NEXORA-Case-012-The-Fall-en.mp4`: 40 s, 1920×1080, 60 qps, em inglês. Pedido do dono: "faça um vídeo falando sobre a queda, reforçando que o projeto ainda tem pontos positivos. Porém diga que os avisos foram dados, e esses avisos foram os
fatores que fizeram cair. Não foi fud, foi apenas um alerta. Diga que apesar dos problemas o projeto não morreu. Não comece dizendo que é scam e deixe o caso aberto… estética igual do caso 1 e 2 do 012, com motion design mais frenético".
É o terceiro do caso: `../parichka-video` (o 1º) e `../parichka-verdict-video` (o 2º).

| Segundos | Cena |
|---|---|
| 0–3,2 | Mandy de sobretudo preto levanta os olhos e toca o chapéu. $PARICHKA, ONE DAY LATER. DOWN 93%. **NOT DEAD.** Voz: "Good to see you again, detective." |
| 3,2–8 | A câmera cai junto com o preço de verdade (US$ 484 mil → ~35 mil) e se afasta: −93%. Voz: "Follow the money." |
| 8–12 | O papel rasga: quatro fotos do vídeo de 24/12 com o carimbo DEC 24. WE SAID IT. "The pool has $35.7K. Selling together would hurt." (frase do vídeo) |
| 12–14,8 | RED FLAG: THE LAUNCH WALLETS ARE OUT. As 30 carteiras viram uma a uma; US$ 484 mil → 158 mil em 36 minutos; 0% com elas |
| 14,8–18 | ALERT: BIG HOLDER. ONE HOLDER. ONE SALE. ALL OF IT. A moeda de 4,65% racha e estoura: −35% com uma venda de US$ 1.615, às 23:21 ET |
| 18–21,2 | ALERT: NEW WALLETS (200 → 108) e ALERT: SNIPERS (4 de 7 fora), na mesma tela |
| 21,2–23,6 | O jornal: WHAT WE FLAGGED IS WHAT HIT IT., com as bandeiras no gráfico |
| 23,6–27,2 | O dedo que nega: IT WAS NOT FUD. JUST AN ALERT. Voz: "Names can be faked. Addresses can't." |
| 27,2–28,8 | Linha reta: IS IT DEAD? O coração bate: **NO.** |
| 28,8–32,4 | STILL STANDING: liquidez nunca mexida; 0% com as carteiras do lançamento; quantas carteiras ainda têm; negociações em 6 horas; a mínima e o preço da leitura |
| 32,4–36 | VERDICT: CASE OPEN. The launch: a red flag. The token: down, not dead. We keep watching. Ela pisca |
| 36–40,4 | Letreiro, `nexorapons.app/mandyfiles/012` e a letra miúda |

**Fatos:** `read.py` lê a Robinhood Chain (todas as trocas do pool e todas as transferências) e grava `data/research/parichka-fall-2026-12-25.json`; `data.py` → `data.json`, que para se algo que o vídeo diz deixar de valer. **Os números são da hora escrita na
letra miúda; o preço muda a cada minuto.**
- **O que o vídeo não diz:** que os avisos sozinhos derrubaram o preço. As carteiras do lançamento foram ~3/4 do dinheiro que saiu na 1ª queda (antes do alerta das 17:06 ET). Depois do alerta, as carteiras marcadas foram cerca de um terço do que saiu; o resto foi de
  outros donos. Está na letra miúda.
- **Correção:** o 2º vídeo e a página do caso dizem 8 snipers com 4,19%. Um deles (`0xf5c4…6157`) só recebe taxas de negociação. São 7, com 2,47% naquela hora; hoje 4 já saíram. Aqui já está certo e avisado na letra miúda.
- 34 segundos antes da venda grande, outro dono, que não estava nos avisos, vendeu 2,92%. Os −35% são só da venda do dono grande.
- Carteira não é pessoa: o vídeo não diz quem são.

**O que há de novo no desenho (mais rápido: 150 BPM):** as trocas de cena são feitas com as duas imagens inteiras (`TR` no `film.js`: chicote, queda, atravessar, papel rasgado, ladrilhos, giro), começam antes da batida e pousam nela, com 8 instantes por quadro em vez de 4; a
câmera persegue a linha do preço; o texto falha por um décimo de segundo quando bate (`slip`); recortes de papel no ar. Na música, o xilofone toca o próprio preço (`band.py`).

## Fazer de novo
A Mandy, o letreiro, a banda e os ruídos são do **MANDY KIT** (branch `claude/stoic-ramanujan-l9nbma`, `out/mandy-kit`). Falas: só bordões já gravados (`again`, `money`, `names`); `flag` e `found` descansaram, porque foram do vídeo anterior.
```
source PASTA/env.sh; export KIT=…/out/mandy-kit SITE_OV=PASTA/ov OVER=PASTA/ov BIG=2.0       # src.png e depth.npy: out/eighteen-seconds/face.py source; sobretudo: wardrobe.py overcoat overcoat_front roll (Blender), depois pack
python3 read.py; python3 data.py
python3 faces.py takes; for i in 0 1 2; do python3 faces.py gen $i 3 & done; wait; python3 faces.py tex; python3 faces.py poses; python3 $KIT/lash.py
for j in 0 1 2 3; do (node shot.js hello $j/4 3; node shot.js names $j/4 3) & done; wait     # e, em ../parichka-video, node clip.js sign 0/1 3
# a piscadela é o fim da tomada `open` de ../mandy-intro/masters (quadros 141 a 221 em $NXV_WORK/clips/open); as quatro fotos são quadros do 2º vídeo (8.6, 17.0, 22.3 e 13.9 s) em $NXV_WORK/then
python3 band.py; node noises.js; python3 mix.py
node rec.js preview 0.5,3.2; for j in 0 1 2 3; do node rec.js part $j/4 & done; wait; node rec.js join
```
