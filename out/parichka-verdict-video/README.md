# Vídeo do caso 012: "CASE STILL OPEN" (24/12/2026)

`NEXORA-Case-012-Verdict-en.mp4`: 39 s, 1920×1080, 60 qps, em inglês. Pedido do dono: falar da coordenação do lançamento, mas dizer que o dev saiu e o token está com a comunidade, então a chance de rug do dev é menor; mostrar os sinais de alerta
(carteiras novas, snipers, tudo somado) e quanto isso dá; reforçar os pontos positivos; "a primeira impressão foi scam, mas o caso está aberto e não é 100% comprovado"; "que não seja fud mas que acenda um alerta". Mesmo estilo do
`../parichka-video` (papel cortado, Mandy em 3D, lupa, jornal, pão, letreiro).

| Segundos | Cena |
|---|---|
| 0–3 | Mandy com a lupa: OUR FIRST LOOK: SCAM; aos 1,5 s o carimbo apaga e entra CASE STILL OPEN. Voz: "Here's what I found." |
| 3–6,5 | THE LAUNCH: 30 WALLETS. ONE MOVE. 52,8% do supply em 11 segundos (a curva de verdade); uma conta em comum liga todas |
| 6,5–9 | RED FLAG: THEN THEY SOLD IT ALL. US$ 43 mil → US$ 113,5 mil; 0% com elas, todas fora às 14:20 ET. Voz: "Red flag: the dev sold." |
| 9–12,5 | GOOD NEWS: THE DEV IS OUT. 0%, liquidez no cofre da Pons, 1.065 carteiras; "A dev rug is less likely now. Not impossible." |
| 12,5–14 | O olho dela na lupa: STILL, KEEP YOUR EYES OPEN. |
| 14–17,5 | ALERT 1: 214 carteiras novas, 21% dos donos (normal: 2% a 8%) → 5,88% do supply, US$ 12,7 mil |
| 17,5–20 | ALERT 2: 8 snipers do 1º minuto ainda dentro → 4,19%, US$ 9,0 mil; "Normal at any launch." |
| 20–22,5 | ALERT 3: um dono grande (4,65%) que mandou tokens para outra carteira (1,17%) → 5,82%, US$ 12,5 mil |
| 22,5–26 | ALL TOGETHER: 16,74% do supply, US$ 36,1 mil de US$ 215,5 mil de mcap (inclui 8 carteiras que esvaziaram lançamentos passados); o pool tem US$ 35,7 mil |
| 26–29,5 | THE GOOD SIGNS: 0% com as carteiras do lançamento; liquidez no cofre da Pons; 1.065 carteiras têm 83%; nenhuma ligação achada entre o dev e os maiores donos |
| 29,5–33 | VERDICT: CASE OPEN. The launch: a red flag. The token today: not 100% proven a scam. No panic. Eyes open. Ela pisca |
| 33–39 | A página do caso (250 mil $NEXORA) e o letreiro com `nexorapons.app/mandyfiles/012` |

**Fatos:** todos saem de `data/research/parichka-holders-2026-12-24.json` por `data.py` → `data.json`, que para se algum não bater. Saldos das 22:06 UTC (17:06 ET); a contagem de carteiras novas é das 21:33 UTC (16:33 ET), a última leitura
completa. Está escrito no fim do vídeo. "Launch wallets" = quem lançou + as 29 carteiras com a mesma conta de comissão no robô de compra. Carteira não é pessoa: o vídeo não diz quem são. A soma não conta ninguém duas vezes.

**Como é feito:** igual ao `../parichka-video/README.md` (mesmo MANDY KIT, mesmas tomadas `found`, `wink`, `lens`, `sign` e a mesma gravação da página em `$NXV_WORK`). `python3 data.py; python3 band.py; node noises.js; python3 mix.py`, depois
`node rec.js preview 0.5,3.2`, `for j in 0 1 2 3; do node rec.js part $j/4 & done; wait; node rec.js join`.
