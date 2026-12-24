# THE NAUGHTY LIST: o filme de Natal do MANDY FILES (24/12/2026)

Pedido do dono: "quero um video com a estetica dos anteriores de feliz natal, com a mandy com gorro procurando 'crianças mas' que seriam os scamers".
`The-Naughty-List-en.mp4`: 54 s, 1920×1080, 60 qps, inglês. Encerra com o neon, o gorro em cima dele e `nexorapons.app/mandyfiles`.

**História:** noite de 24 de dezembro, neve na janela. Alguém entra na ponta dos pés; a Mandy, de gorro, já estava esperando. Ela desenrola a lista dos malcomportados (devs que venderam tudo em segundos) e acha
os três disfarçados: um presente que se mexe (o Reincidente de duende), a rena de nariz vermelho (o Sócio) e o Papai Noel de barba falsa (o Chefão). Fila, foto, carimbo NAUGHTY e um pedaço de carvão.

**Os fatos** (lidos na blockchain em 24/12/2026, 17:39 UTC; ficam no `case.json`, fora do repositório até o vídeo sair): todos os lançamentos da Pons em 7 dias. Contam **devs**, não tokens, em "sold it all"
(tudo o que tinham, nos 3 primeiros minutos). Tokens novos, que nunca saíram em vídeo; cada um conferido com `red_flags.py check`. Endereço não é pessoa: nunca dizer quem é, nem quanto alguém ganhou.

**Vozes:** só falas já gravadas (a cota da ElevenLabs volta em ~03/01/2027); quais em `lines.json`.
**Música:** cantigas de domínio público em jazz (`score.py`); nenhuma canção protegida é tocada nem citada.

## O que é novo aqui (já está no `../mandy-kit/`)
- `xmas.js`: gorro de veludo com barra de pelo e pompom que tem peso (`crown(M)` veste a Mandy, `santa()` faz um avulso), árvore com luzes, presentes, laço, neve que cai e neve assentada, pisca-pisca, duende, galhada, nariz
  aceso, barba falsa com elástico (`dressUp(lobo, quem)`), a lista que desenrola.
- `wolf.js`: `coat({wh})`, pelo branco de verdade (a luz atravessa); antes saía cáqui.
- `mandy.js`: `U.tr` e `U.trt`, a árvore refletida nos olhos dela.
- `fx.js`: pé de meia, guizo, papel, lápis, caixa que se mexe, elástico, flash, carvão, vento.

## Gravar de novo
Preparar a máquina como no `../mandy-kit/README.md`. `bash build.sh` → `node info.js` → `python3 score.py`, `node fx.js`, `python3 mix.py` → `node rec.js` (28 pedaços, 4 de cada vez, ~2 h) → `node rec.js join`.
