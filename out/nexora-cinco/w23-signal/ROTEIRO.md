# NEXORA · Mandy Signal (15,5 s, 16:9, inglês, com a voz da Mandy)

Curta no estilo do `w16-tokens` (skill `af-120b-short`). Pedido do dono: "faça um da Mandy achando um token, mandando pra
comunidade no X, no Telegram e no FOMO, e a comunidade entrando e o token explodindo". Token, números do token, posts e
gráfico são fictícios (selo ILLUSTRATIVE SIMULATION); os contadores do radar (482 · 443 · 39) são os reais de 19/12. O
perfil do token segue a regra de assimetria do dono (barato, muitas carteiras inteligentes, dev que nunca vendeu com queima,
holders espalhados, liquidez boa). Fala gravada (Brittney, 39 caracteres, uma tomada): "Found one. Sending it to the
community.", separada em duas frases por `vo_split.py` (`python3 vo_split.py 0.66 2.72` → `audio/vo_b`).

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, MANDY SIGNAL em dourado, FIND · SHARE · WATCH |
| 1–3,5 | MANDY'S RADAR: o feixe varre os lançamentos; 482 analisados / 443 reprovados / 39 aprovados (radar de 19/12); três reprovados com motivo, um por meia batida (DEV SOLD 1,25 · LOW LIQUIDITY 1,5 · HONEYPOT RISK 1,75); o feixe trava no token dourado (2,0): $TOKEN A · PASSED THE FILTER ✓; a Mandy no retrato: "Found one." (2,2); cursor, clique (3,0) e zoom brusco |
| 3,5–7,75 | 01 WHY MANDY PICKED IT: cartão do $TOKEN A (liquidez $11K, volume $27K) e uma linha por batida: FDV $18K · CHEAP (4,5) · SMART WALLETS IN 31 (5,0) · DEV SOLD NEVER · 6% BURNED (5,5) · HOLDERS 142 · TOP HOLDER 3% (6,0); carimbo PASSED (6,5); SEND TO COMMUNITY com X, Telegram e FOMO acendendo (6,625 · 6,75 · 6,875); a Mandy: "Sending it to the community." (5,66–7,15); clique em SEND (7,25), os três canais saem voando |
| 7,75–8 | zoom brusco no SENT ✓ + silêncio seco |
| 8–10 | 02 SENT TO THE COMMUNITY: um celular por meia batida: o post da NEXORA no X (8,0; respostas e contadores subindo), o grupo do Telegram (8,5; a comunidade respondendo, corações) e o sinal da Mandy no FOMO (9,0; avatares entrando, "+N following this signal") |
| 10–11 | os celulares sobem; o gráfico do $TOKEN A entra (marca MANDY SIGNAL) e os avatares voam dos celulares para a ponta da linha; FDV e HOLDERS subindo |
| 11–12 | o token dispara: explosão na ponta, THE COMMUNITY CAME IN; FDV $18K → $242K, HOLDERS 142 → 1.948 (fictícios); chicote |
| 12–15,5 | retrato da Mandy com X · Telegram · FOMO, NEXORA MANDY SIGNAL · FIND. SHARE. WATCH. · rodapé X @nexora_Pons · t.me/nexoraaipons · MANDY ON FOMO e o aviso (simulação, token fictício, maquetes, não é sinal de compra, não é recomendação) |

- `timeline.py` → `tl.json`; `film.html` (cenas); `music.py`: 120 BPM, Mi menor (Em9 · Cmaj7 · G6 · Dadd9), pings de radar no
  riff, queda C → D → Em → G (um por segundo; rufo de 10 a 11, impacto e tema uma oitava acima no disparo), fim em Gmaj9;
  efeitos só do site; −14 LUFS.
- Legenda embutida: `python3 ../common/short_srt.py .`
- Render (dentro de `out/nexora-cinco`, com o servidor da skill no ar):
  `bash common/render_short.sh w23-signal NEXORA-Mandy-Signal-15s "NEXORA · Mandy Signal"`; conferir com
  `python3 common/verify.py w23-signal 0.5,2.4,4.8,6.8,8.4,9.6,10.6,11.4,13.8`.
- Legenda do post: `NEXORA-Mandy-Signal-15s.X.txt`.
