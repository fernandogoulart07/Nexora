# NEXORA · Mandy · Elysium (58 s) · nota de entrega

## Arquivos
- `NEXORA-Mandy-Elysium-58s.mp4`: master com 1.740 quadros (58,0 s).
  - Imagem: 1920×1080, 30 fps CFR, H.264 High, yuv420p, Rec.709 SDR.
  - Áudio: AAC estéreo, 48 kHz, 256 kb/s.
  - `faststart` ligado.
  - Legendas em inglês **gravadas na imagem**, no terço inferior.
  - Também vai uma faixa de legenda `mov_text` em inglês, desligada por padrão.
- `NEXORA-Mandy-Elysium-EN.srt`: as mesmas legendas em arquivo editável. São 16 frases, com tempos tirados da voz final.

## Voz (Brittney, `eleven_multilingual_v2`)
Foi gravado um take por fala, e os takes estão em `audio/takes/`.

| Fala | Take | Velocidade |
|---|---|---|
| 1 | `vo1_a` | 1.0 |
| 2 | `vo2_c` | 0.8 |
| 3 | `vo3_a` | 1.0 |
| 4 | `vo4_b` | 0.9 |
| 5 | `vo5_a` | 1.0 |
| 6 | `vo6_a` | 1.0 |
| 7 | `vo7_e` | 0.8 |
| 8 | `vo8_a` | 1.0 |
| 9 | `vo9_c` | 0.8 |

- Os ajustes de voz foram os mesmos em todos os takes: stability 0.55, similarity 0.8, style 0.08 e speaker boost.
- Cada take recebeu o texto da fala anterior e o da seguinte, para manter a mesma interpretação entre as falas.
- Os takes foram nivelados a −20 LUFS antes da mixagem.
- A transcrição com o Scribe confirmou "Nexora", "Elysium" e "Mantle" em todos os takes escolhidos.
  - A fala 7 foi regravada porque a primeira versão soava "Nexxera".
- Todas as falas cabem nas janelas do roteiro. A fala 8 termina 0,02 s depois do fim da janela.
- Pausas: +0,20 s depois de "Fifty wallets." e +0,15 s depois de "link.".

## Sincronização labial: AINDA FALTA
Nesta sessão só existiam os loops mudos da Mandy (`idle`, `point`, `listening`, `wave`), e não havia ferramenta de sincronização labial. As três falas em quadro foram montadas com esses loops, e a voz está correta e no tempo certo. Os lábios **não** acompanham a fala nos três takes abaixo, que precisam de takes com sincronização labial verificada:

| Cena | Tempo | Loop usado |
|---|---|---|
| 1 · close médio, olhando para a lente | 00:00.55–00:04.26 | `idle` |
| 4 · três-quartos, indicando o grafo | 00:20.05–00:24.28 | `point` |
| 9 · fechamento, no eixo da abertura | 00:52.00–00:55.35 | `listening` |

- Na cena 4, o loop `point` mantém o olhar no painel durante toda a fala. Falta o olhar que volta do grafo para a lente.
- Para trocar esses planos, basta renderizar os clipes sincronizados a 30 fps e com o mesmo tratamento de alfa (alfa empilhado, como em `data/mandy_loops.json`). Eles entram no lugar das poses em `SHOTS` (`film.html`), e as janelas acima já incluem 6 a 12 quadros de margem.

## Dados checados (32 de 32)
O `manifest.py` lê `NEXORA-50-Wallets-Elysium.json` e para se algum número divergir. O `stats.js` conta o que a cena realmente desenha.
- O mapa geral desenha 50 wallets, 260 tokens e 671 vínculos: 44 `HELD ≥ $20` e 627 `RECORDED ACTIVITY`.
- O $LXM tem nota bruta de 91.1. As 19 wallets da coorte receberam 5,000,000 LXM cada de `0xB297…6B9C`. São 19 recebimentos em 17 transações: duas transações pagaram duas wallets cada, então dois hashes aparecem duas vezes na lista, como está no JSON.
- O pódio é 01 $MANT3L 81.1, 02 $BROCCOLI 80.7 e 03 $MOTION 79.8.
- Componentes da $MANT3L: 82.0 / 64.5 / 96.0 / 96.0 / 59.4. A soma ponderada dá 81.1.
- Wallet #12 `0x05E0…BC57`: Wallet Score 82.0, $115.19 de saldo, entrada `0xaabf46…246d` no bloco 18,421,876.
- Pool da $MANT3L: liquidez $8.86K, FDV $12.57K, volume 24h $24.72K e risco de liquidez alto.

## Mixagem
- A trilha é original, a 90 BPM, sintetizada em numpy. Os efeitos ficam presos aos eventos de `tl.json`.
- A música recua 6 dB durante a fala. Durante a fala, a voz fica 8 a 18 dB acima da música; os 18 dB são da queda antes de "One sender".
- Final: −15,0 LUFS integrados e pico verdadeiro de −1,9 dBTP antes do AAC.

## Como gerar de novo
1. Dados: `python3 manifest.py NEXORA-50-Wallets-Elysium.json`
2. Voz: `python3 vo.py` e depois `python3 vo_build.py`
3. Timeline: `python3 timeline.py`
4. Quadros da Mandy: `python3 mandy_extract.py idle point listening`
5. Áudio: `python3 audio.py`
6. Render: sirva a pasta na porta 8150 e rode `./render_all.sh`
7. Conferência: `python3 verify.py NEXORA-Mandy-Elysium-58s.mp4`
