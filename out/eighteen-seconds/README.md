# EIGHTEEN SECONDS (22/12/2026)

Animação feita do zero (nenhuma tela do site), pedida pelo dono: "uma animacao feita do 0 com a estetica e musica do site, colocando a
mandy em primeiro plano em plano fechado / use o caso dos 18 segundos". 51,5 s, 1920×1080, 60 quadros por segundo, em inglês.
**Sem marca, sem link e sem o nome do projeto** ("nao iremos anunciar o projeto"). `Eighteen-Seconds-en.mp4`.

**História:** o caso 002 do MANDY FILES ($NODAL). Do segundo 12,0 ao 29,9 o filme corre em tempo real: são os 17,9 s entre o lançamento e
a venda. Tudo o que aparece foi lido na blockchain: `0xe49d…7ec4`, lançado em 21/12/2026 às 17:09:50 UTC com 1,5 ETH, o dev ficou com 47% da
oferta e vendeu tudo numa transação só; o mesmo nome saiu 40 vezes em 75 min, por 37 carteiras, e em 32 o dev vendeu. O dev **não lucrou**
(pagou 1,5 ETH e recebeu 1,5 ETH): nunca dizer que ganhou. Os 40 retratos são silhuetas desenhadas, com o CA e a hora reais de cada token.

**Voz:** as falas próprias desse caso ainda não estão gravadas (a cota da ElevenLabs volta por volta de 03/01/2027). O filme usa falas da Mandy que já
estavam gravadas em inglês (`VO` em `acting.py`). Quando a cota voltar, dá para gravar uma narração só para ele.

## Como é feito
| Arquivo | O que faz |
|---|---|
| `face.py`, `acting.py` | o rosto: a pose séria do terminal (`assets/mt/b05`) ampliada, com batom, animada pelo LivePortrait (olhar, piscada, boca com a voz, sorriso, piscadela) e separada em luz, recorte, vermelho e relevo; `poses.json` leva o movimento da cabeça ao chapéu |
| `gfx.js` | o motor (three.js): luz com persiana ou com letras projetadas, fumaça, sombra da aba, foco, desfoque de movimento, brilho, sépia que só guarda o vermelho, grão |
| `models.js` | chapéu, casaco, relógio, fichas, folha datilografada, letreiro, retratos e o 18 |
| `film.js` | as cenas, na batida: 120 por minuto, um compasso = 2 s |
| `score.py` | a música: o tema do MANDY FILES reescrito para uma banda (contrabaixo, vassourinhas, piano, vibrafone, trompete com surdina, sax, cordas, metais), com instrumentos amostrados (MuseScore_General, licença MIT) |
| `fx.js` | os ruídos: os da página MANDY FILES e os do site, mais chuva, disco velho e o vidro, feitos com o mesmo motor |
| `mix.py` | a mixagem: música abafada até o título, fita que para no segundo 26, volume que baixa na voz, −14 LUFS |

## Gravar de novo
`NXV_MODELS` = pasta com os modelos (LivePortrait em ONNX, realesrgan, clear_reality, profundidade, MuseScore_General.sf3); `NXV_WORK` = pasta de trabalho
com `npm i three@0.188` e as falas em `vo/*.f32` (48 kHz, mono).
```
python3 face.py source; python3 face.py gen s1 0 1 (e s3 s4c s4e s5 s7 s8); python3 face.py poses; python3 face.py tex s1 0 1 (idem)
python3 score.py; node fx.js; python3 mix.py
node rec.js preview 3.0,31.9        # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # pedaços (CUT em rec.js), em paralelo
node rec.js join                    # junta com o som (x264 CRF 21, tons escuros um pouco mais claros para o celular)
```
Sem placa de vídeo: ~5 s por quadro do rosto e ~2 s por quadro do filme.
