# Vídeo do caso 012: "$PARICHKA IS A SCAM" (24/12/2026)

`NEXORA-Case-012-en.mp4`: 25 s, 1920×1080, 60 qps, em inglês. Pedido do dono: vídeo rápido no estilo After Effects com a estética do MANDY FILES, "começar sem mistério, dizendo o nome do projeto, mostrando de cara que é scam e
apresentando as provas depois", o caso no site com a chamada para abrir (PREMIUM, 250 mil $NEXORA) antes do letreiro; e "deve ficar no estilo desse" (o LOOK CLOSER dos vídeos curtos: papel recortado, retícula, letras Limelight em duas
tintas, lupa, jornal, tarja datilografada, letreiro de neon).

| Segundos | Cena |
|---|---|
| 0–2,5 | Mandy com a lupa, `$PARICHKA IS A` e o carimbo **SCAM** já no primeiro quadro; "Here's what I found." |
| 2,5–5,5 | PROOF 1: o jornal LUCKY COIN.; a lupa para na moeda dentro do pão: 20.8% TO THE LAUNCHER, "Grabbed inside its own launch." |
| 5,5–8,5 | PROOF 2: SOLD IT ALL.; o cronômetro com as 20 vendas nos segundos de verdade, uma moeda para cada; 20 SECONDS; $766 in, $3,550 out |
| 8,5–12 | PROOF 3: a parede com os 408 lançamentos (nomes e tempos de verdade), a lupa no $PARICHKA; 408 LAUNCHES. BY ONE WALLET. 106 DAYS. IT KEPT NONE. |
| 12–15 | MEANWHILE: $472K PEAK., o gráfico do preço com a bandeira LAUNCHER OUT 1:06 PM ET; a lupa: 1,170 WALLETS LEFT HOLDING |
| 15–18,5 | A página do caso sendo jogada (`nexorapons.app/mandyfiles/012`) e o dedo da Mandy cortando a fatia: SEE THE WHOLE CASE ON THE SITE. |
| 18,5–21 | OPEN CASE 012. It unlocks with 250,000 $NEXORA in your wallet. You keep them. Ela pisca |
| 21–25 | Letreiro, `nexorapons.app/mandyfiles`, @nexora_Pons e a letra miúda |

**Fatos:** todos saem do caso do site (`data/nexora_mandy_files.json`, caso 012) por `data.py` → `data.json`, que para se algum não bater. Lidos na Robinhood Chain em 24/12/2026 até 19:47 UTC (2:47 PM ET); os 1.170 donos são daquela
hora. Horários em ET. O contrato é `0x402c2a9d5a97b89381c5159006113735c9b7e9b3`: há cópias com o mesmo nome. **"Scam" é a palavra que o dono pediu para o vídeo;** a página do caso diz "padrão de golpe". Endereço não é pessoa: o vídeo não
diz quem controla a carteira, não cita o autor do post sobre o pão e não sugere ligação entre os dois. Seis nomes de tokens com palavrão aparecem tapados (`█████`) na parede.

## Como é feito
A Mandy, a lupa, o dedo, o letreiro e a banda são do **MANDY KIT**, que está no branch `claude/stoic-ramanujan-l9nbma` (`out/mandy-kit`, com o `README.md` que explica o que instalar e o `env.sh`); as cenas partem dos três vídeos curtos
(`out/mandy-promos`, mesmo branch). Aqui ficam só os arquivos deste vídeo.

1. `takes.py`: o rosto (só os segundos usados das tomadas `k1` e `r3` do kit). Em computador sem AMX os modelos rodam em f32 (o bf16 é emulado e leva 4× mais) e só parte dos quadros é gerada; o kit completa os outros pelo movimento.
2. `clips.js`, `clip.js`: as tomadas em 3D com fundo transparente (`found`, `wink`, `lens`, `tap`) e o letreiro (`sign`).
3. `site.js`: grava a página do caso (servidor local com o site) sendo jogada, quadro a quadro. **Refazer se o caso mudar.**
4. `lib.js`, `v.js`, `film.js`, `film.html`: a montagem em função do segundo, quatro instantes por quadro.
5. `band.py` (música nova, ré menor, 120 BPM: uma nota do xilofone para cada venda, na hora dela), `noises.js` (só ruídos do kit) e `mix.py` (−14 LUFS; a voz é a gravação que já existia, sem gastar a cota).

```
source PASTA/env.sh; export KIT=…/out/mandy-kit            # NXV_WORK, NXV_BAND, NXV_MODELS, NXV_OV
python3 data.py; node site.js $NXV_WORK                    # com o site em 127.0.0.1:8765
python3 takes.py lines; python3 takes.py gen; python3 takes.py tex; python3 takes.py check
for c in found wink lens tap sign; do node clip.js $c 0/1 3; done
python3 band.py; node noises.js; python3 mix.py
node rec.js preview 0.5,3.2                                # fotos em $NXV_WORK/prev
for j in 0 1 2 3; do node rec.js part $j/4 & done; wait; node rec.js join
```
