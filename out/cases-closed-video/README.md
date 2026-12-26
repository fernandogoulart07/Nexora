# Dois vídeos, dois casos fechados em cada (26/12/2026)

Pedido do dono: "faça 2 vídeos after effects com a estética da detetive Mandy cada um fechando 2 casos (pesquisar o caso, fechar, depois postar no site os casos fechados)".
1920×1080, 60 qps, 32,4 s, em inglês. Mesmo papel recortado do vídeo do caso 012 (`../parichka-close-video`), no tempo da banda do site (76 por minuto: 1 compasso = 3,16 s, uma cena por compasso).

| Arquivo | Casos | Nome na tabela dos bordões |
|---|---|---|
| `NEXORA-Cases-001-005-Closed-en.mp4` | 001 The Boss e 005 The Partner | One Pocket |
| `NEXORA-Cases-003-004-Closed-en.mp4` | 003 The Repeat Offender e 004 Clean Hands | Half of the Answer |

**Roteiro (os dois iguais):** abertura com a lupa e o endereço datilografado → o 1º caso (2 compassos: o desenho e SOLD) → a última leitura dele, em jornal → o 2º caso (2 compassos) → a última leitura → as duas pastas fecham com o carimbo CLOSED, ela toca no chapéu → letreiro e `nexorapons.app/mandyfiles`.
- **One Pocket:** 56 devs entregam o pacote à mesma carteira (os 56 pontos); SOLD, 56 OF 56, 55 em até um minuto; 37 lançamentos pagos com o ETH dela, 4,02 ETH das vendas, 0 dos 56 tokens listados hoje; a segunda carteira pagou 2 devs do Chefão, comprou 19 tokens dele e teve 3 pacotes próprios.
- **Half of the Answer:** 25 fichas que viram SOLD com o tempo de cada uma; 25 OF 25, 20 em até um minuto; último lançamento em 22/12, o que mais vale hoje vale US$ 3.060; no caso 004 o dev no meio com 0 vendas e os 11 endereços, 5 ficam vermelhos; 6,04 ETH por uma ponte; "The token still trades. We do not call it a scam."

**Fatos:** saem de `data/research/cases-close-2026-12-26.json` (`scripts/radar/case_shut.py`: blockchain e cotação pública, 26/12/2026 04:55 UTC) e dos arquivos dos casos, por `data.py` → `data.json`, que para se algum não bater. As fichas do caso 003 não mostram o nome dos tokens (alguns levam nomes de pessoas). Carteira não é pessoa.

**Bordões** (dois por filme, gravações que já existiam, de `out/mandy-kit/bordoes/en`): One Pocket = "Here's what I found." e "Follow the money."; Half of the Answer = "Back already?" e "Red flag: the dev sold.". As falas são em off (boca fechada).

**Como é feito:** a Mandy vem dos clipes da mesa do site (`assets/noir/c-loupe`, `c-photo`, `c-hat`), o letreiro do fim de `../parichka-verdict-video`, a música de dois trechos da banda do site (`assets/band`), a pasta que fecha é o som do site (`assets/noir/o-shut`). Do kit (branch `claude/stoic-ramanujan-l9nbma`) só `fx.js`, `fonts/`, `bordoes/en` e `../daily-video/site_sfx.js`: `KIT` aponta para uma cópia de `out/mandy-kit` com `scripts/` ao lado.

```
export KIT=…/out/mandy-kit NXV_WORK=PASTA
python3 data.py; ./prep.sh
for F in a b; do export F; node noises.js; python3 mix.py; node rec.js preview 2.2,14.5,25 2
  for j in 0 1 2 3; do node rec.js part $j/4 & done; wait; node rec.js join; done
```
