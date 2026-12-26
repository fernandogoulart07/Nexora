# Vídeo do caso 012: "CASE CLOSED" (26/12/2026)

`NEXORA-Case-012-Closed-en.mp4`: 23 s, 1920×1080, 60 qps, em inglês. Pedido do dono: "faça um vídeo falando do caso aberto do 0x402c… concluindo que não era 100% scam, mas que os alertas foram feitos, fale do mcap que caiu pra 12k e
feche o caso, animação curta e simples seguindo a identidade dos outros episódios". Mesmo papel recortado dos dois vídeos do caso (`../parichka-video`, `../parichka-verdict-video`), no tempo da banda do site (76 por minuto: 1 compasso = 3,16 s).

| Segundos | Cena |
|---|---|
| 0–3,2 | A Mandy com a lupa, `$PARICHKA`, ONE LAST LOOK. e o endereço do contrato datilografado. Voz: "Names can be faked. Addresses can't." |
| 3,2–6,3 | WHAT WE SAID: THE ALERTS WERE GIVEN. Três papéis: 24/12 primeira leitura (parece golpe), 24/12 segunda leitura (caso aberto, 3 alertas), os alertas (carteiras novas, snipers, um dono grande) |
| 6,3–12,6 | THE PRICE: o gráfico do valor de mercado na hora de verdade de cada leitura (US$ 472,6 mil no topo, US$ 215,5 mil no dia dos alertas, US$ 12,7 mil agora) e DOWN 97% |
| 12,6–15,8 | Jornal: NOT 100% A SCAM. 0% com as carteiras do lançamento; a liquidez nunca foi tirada; nenhuma ligação achada entre quem lançou e os maiores donos. "But the launch was a red flag. And we said so." |
| 15,8–18,9 | A pasta do caso fecha, o carimbo CLOSED, ela toca na aba do chapéu. "The alerts were given. Case closed." |
| 18,9–22,9 | Letreiro, `nexorapons.app/mandyfiles/012`, @nexora_Pons e a letra miúda. Voz: "Happy hunting, detective." |

**Fatos:** saem de `data/research/parichka-close-2026-12-26.json` (feito por `scripts/radar/case_close.py`: cotação pública e blockchain, 26/12/2026 02:29 UTC) e do caso do site, por `data.py` → `data.json`, que para se algum não bater. No gráfico, a linha
cheia é o que o arquivo tem minuto a minuto; a pontilhada liga duas leituras (está escrito na tela). O vídeo não diz por que o preço caiu nem quem vendeu. Carteira não é pessoa.

**Bordões:** dois, da tabela (`scripts/mandy_bordoes.py`, filme "Case Closed"): "Names can be faked. Addresses can't." (prioridade 1) e "Happy hunting, detective.". Gravações que já existiam; nada gasto na ElevenLabs.

**Como é feito (mais simples que os outros dois):** não precisa das tomadas em 3D nem dos modelos do MANDY KIT. A Mandy vem dos clipes da mesa do site (`assets/noir/c-loupe` e `c-hat`, de sobretudo preto, boca fechada: as falas são em off), o
letreiro vem do fim do vídeo anterior, a música é um trecho da banda do site (`assets/band/a1`) e a pasta que fecha é o som do site (`assets/noir/o-shut`). Do kit (branch `claude/stoic-ramanujan-l9nbma`) só são usados `fx.js` (os ruídos),
`../daily-video/site_sfx.js` e as fontes: `KIT` aponta para uma cópia de `out/mandy-kit` com `scripts/` ao lado.

```
export KIT=…/out/mandy-kit NXV_WORK=PASTA
python3 ../../scripts/radar/case_close.py      # só para ler de novo (muda os números)
python3 data.py; ./prep.sh; node noises.js; python3 mix.py
node rec.js preview 0.4,9.0,17.2 2              # fotos em $NXV_WORK/prev
for j in 0 1 2 3; do node rec.js part $j/4 & done; wait; node rec.js join
```
