# Mandy no fomo e $TIBBIR no Altcoinist (24/12/2026)

Dois vídeos curtos, 1920×1080, 60 qps, em inglês, sem voz, 120 BPM. A Mandy aparece já no 1º quadro (regra do dono) e cada vídeo mistura a cara da
NEXORA (azul-noite, os vídeos da Mandy, telas reais do site) com a do app.

| Arquivo | Duração | Batidas |
|---|---|---|
| `Mandy-is-on-fomo-en.mp4` | 37 s | 0 Mandy is on **fomo** → 8 o perfil dela (@nexora_pons) → 16 "1000x is rare. It's also real." → 20 $PONS, 28 $WALLET, 32 $HOOKR: o número sobe junto com o gráfico real → 36 "Most never get there. So she keeps hunting." → 40 a noite toda escaneando (hora de Nova York) → 56 "Until she finds the best runner." → 64 Follow the hunt |
| `Mandy-1000x-is-rare-en.mp4` | 29 s | o mesmo vídeo, a partir de "1000x is rare" (batida 16), a pedido do dono: `SEG=480-555 node rec.js video` + os pedaços 03 a 11, com a música a partir de 8 s |
| `TIBBIR-on-Altcoinist-en.mp4` | 29 s | 0 One token. → 4 $TIBBIR → 8 Altcoinist, Top Finds → 20 1,371x, $331K → $454M → 30 saiu da Base, hoje na Robinhood Chain, com o contrato atual → 40 o botão do Altcoinist no site real → 48 $TIBBIR on Altcoinist |

- **Números (`data/numbers.json`):** no vídeo do fomo, `x` = maior fechamento diário ÷ fechamento da 1ª hora do 1º pool (GeckoTerminal, lido em 24/12 00:2x UTC).
  No do Altcoinist, os da lista Top Finds da página inicial deles, lidos no mesmo dia. Os dois dizem na tela a fonte, as datas e que hoje os tokens estão bem
  abaixo do topo. Não são operações da Mandy: nunca escrever que os sinais dela fazem 1000x.
- **$TIBBIR trocou de contrato** em setembro de 2026: o da Base (`0xA4A2…6e00`) é o antigo; o atual é `0x4db7374E966097be94C6680d49156D580F097Bbf`, na Robinhood
  Chain (aviso do CoinGecko). Só o atual aparece.
- **Indicação:** nenhum dos dois fala do link de indicação (pedido do dono). Os termos do fomo (8.3(e)) pedem avisar que o link é de indicação, não prometer
  ganhos e ter autorização por escrito para usar a marca ou pôr anúncio pago.
- **GeckoTerminal tem clones** com o mesmo símbolo ($PONS / USDG criado em 23/12…): usar sempre o pool original, em `numbers.json`.

## Gravar de novo
```
python3 -m http.server 8765 --bind 127.0.0.1                      # na raiz do repositório
export NXV_WORK=/tmp/work
./prep.sh $NXV_WORK                                               # a Mandy recortada, 60 qps, com a luz de cada marca (~12 min)
(cd ../clean-video && node site.js rec buy $NXV_WORK)             # o menu Buy Token do site; também o trecho tvs, para as TVs
python3 score.py fomo; python3 score.py alt                       # música → FILME/audio/mix.wav (a do Altcoinist foi baixada 0,9 dB: o AAC passava perto do limite)
FILM=fomo node rec.js preview 0,6,24                              # quadros por batida → prev/
FILM=fomo JOBS=4 node rec.js all Mandy-is-on-fomo-en.mp4
FILM=alt JOBS=4 node rec.js all TIBBIR-on-Altcoinist-en.mp4
python3 check.py Mandy-is-on-fomo-en.mp4 4,20,28,32,64            # cortes e som em cima da batida (no outro: 4,8,20,30,40)
```
Fontes: Figtree (parecida com a Aeonik do fomo), Kanit (a do site do Altcoinist) e Inter, todas OFL. Logos do fomo e do Altcoinist pertencem às empresas.
