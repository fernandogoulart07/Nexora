# THE SUITCASE (24/12/2026)

Filme 3D do caso 009 do MANDY FILES. Pedido do dono: "tem 3 casos novos, em 2 deles quero um vídeo em 3D padrão, no outro quero um vídeo que alterne entre mostrar o site
funcionando e o filme passando. Faça 1 por 1." 74,4 s, 1920×1080, 60 quadros por segundo, em inglês. `The-Suitcase-en.mp4`.

**História (Base):** o mesmo dinheiro abre um token atrás do outro. Entra na liquidez, fica cerca de três minutos, sai, e a carteira seguinte leva para o próximo. No filme
ele é uma mala vermelha num hotel: cada quarto é um token, cada etiqueta colada na mala é um token de verdade da amostra. Números de `case.json`, lidos na blockchain em
24/12/2026 às 2:40 da manhã em Nova York (07:40 UTC): 11.112 tokens, 11.111 carteiras, 504 num dia e nunca dois ao mesmo tempo, 47 passagens seguidas de mão em mão; nos últimos 48 tokens,
8.657 trocas, quase todas de 108 carteiras do mesmo contrato, e de fora só 11 carteiras com 0,038 ETH. Só contam os 4 valores em ETH do caso (o de 2,511342 fica fora da conta).
Endereço não é nome: nunca dizer quem carrega a mala. A última pergunta do filme é essa, "Who carries it?".

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`). A cota da ElevenLabs volta por volta de 03/01/2027.

**Rosto da Mandy:** calculado um quadro sim, um não (todos enquanto uma pálpebra se mexe); o do meio é interpolado por fluxo óptico entre os dois vizinhos (`acting.py half` e `fill`).

**Música:** original, em sol menor, 100 por minuto. A melodia é o valor que passa de mão em mão, 7,513421, lido como graus da escala; quando a mala troca de mão, a melodia troca de instrumento.
Instrumentos gravados de verdade (CC0), tocados pelo `band.py`.

## O que é novo em relação aos filmes anteriores
| Arquivo | O que faz |
|---|---|
| `hotel.js` | o hotel: corredor, portas com número de latão, recepção com o quadro de chaves, elevador, fachada à noite com as janelas, a mala e as etiquetas |
| `film_head.js` + `film_tail.js` + `film_scenes.js` → `bash build.sh` → `film.js` | cenários, instantes e cenas |
| `acting.py` | as quatro tomadas da Mandy: `takes`, `half`, `fill`, `tex`, `poses`; depois `lash.py` |
| `score.py`, `fx.js`, `mix.py` | partitura, ruídos e mixagem (−14 LUFS) |

O resto é o MANDY KIT, igual ao dos outros filmes (branch `claude/stoic-ramanujan-l9nbma`). `fx.js` usa também `../daily-video/site_sfx.js`, e `mix.py`, `../nexora-trio/common`.

## Gravar de novo
Precisa das pastas `NXV_MODELS` (LivePortrait, GFPGAN, Ditto), `NXV_BAND` (instrumentos CC0) e `NXV_WORK`.
```
python3 acting.py takes; for s in s1 s2 s3 s4; do python3 acting.py half $s; python3 acting.py fill $s; python3 acting.py tex $s; done; python3 acting.py poses; python3 lash.py
bash build.sh; node info.js; python3 score.py; node fx.js; python3 mix.py
node rec.js preview 15,24.9 4       # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # 31 pedaços; vários processos ao mesmo tempo pegam cada um o próximo livre
node rec.js join
```

## Revisão de 25/12/2026
Trechos refeitos: 20, 24, 25 e 27 a 30. Legendas que cobriam a boca da Mandy (a câmera desce quando elas entram), a piscadela vista de baixo e sem a sombra da mão em cima do olho, o homem de fora como silhueta sólida (antes
parecia transparente) e o cartão final com o caso e o endereço `nexorapons.app/mandyfiles/009`. Legenda do post: `../legendas-x.md`.
