# Follow the Swap · nota de entrega

**Arquivos:** `NEXORA-Follow-the-Swap-Base.mp4` (1.620 quadros, 54,000 s), `NEXORA-Follow-the-Swap-Base.en.srt` (12 blocos) e `NEXORA-Follow-the-Swap-Base.X.txt` (250 caracteres).

## Corte: versão narrada
As três falas em quadro estão com a Mandy em enquadramento de reação, sem sincronia labial: não há take falado nem rig de visemas nesta sessão, só os loops silenciosos `idle`, `point` e `listening`.
Trechos que dependem de um take novo com boca:
- cena 1: 0:00.55–0:04.43 (`idle`);
- cena 4: 0:19.55–0:24.33 (`point`);
- cena 7: 0:45.65–0:50.17 (`listening`).

## Dados (conferidos no recibo pelo RPC público da Base)
- Bloco 67.669.145, 2026-12-08 10:03:24 UTC, status sucesso, `from` = wallet 0x0f00…8280, `to` = router 0x0b0b…0a7e.
- WETH 0,024908 da wallet para a pool 0x2159…27c7; VIRTUAL 132,909005250568767026 da pool para a wallet; terceira linha WETH 0,00024908 da pool para 0x561e…6237 (mostrada como secundária).
- Pool do Aerodrome (factory 0x420D…40Da, volátil), token0 VIRTUAL, token1 WETH. CA do VIRTUAL na Base: 0x0b3e328455c4059EEb9e3f84b5543F74E24e7E1b.
- Detalhes em `manifest.json` (10 conferências, todas OK) e `receipt.json`.

## Voz (Brittney, eleven_multilingual_v2, uma tomada WAV por fala)
| Fala | Tomada | Velocidade | Posição | Janela |
|---|---|---|---|---|
| 1 | `vo1_b.wav` | 0.9 | 0.55–4.43 s | até 4.80 s |
| 2 | `vo2_d.wav` | 0.72 | 5.65–10.01 s | até 10.95 s |
| 3 | `vo3_c.wav` | 0.8 | 12.00–16.64 s | até 18.10 s |
| 4 | `vo4_d.wav` | 0.72 | 19.55–24.33 s | até 25.90 s |
| 5 | `vo5_c.wav` | 0.8 | 27.95–34.86 s | até 35.85 s |
| 6 | `vo6_c.wav` | 0.8 | 37.20–42.61 s | até 43.95 s |
| 7 | `vo7_c.wav` | 0.8 | 45.65–50.17 s | até 51.20 s |

Pronúncia conferida pelo Scribe (fala → texto): as 7 tomadas voltaram com o texto do roteiro.

## Técnico
H.264 High 1920×1080, 30 fps CFR, yuv420p, Rec.709; AAC 48 kHz estéreo 256 kb/s; −15,1 LUFS integrados, pico verdadeiro −1,5 dBTP; legenda em inglês queimada no quadro e também como faixa mov_text; faststart.
Trilha original a 88 BPM (Fmaj9 · Am7 · Dm9 · B♭maj7), com efeitos ligados aos eventos: clique no registro, tom grave na saída de WETH, vidro quente na chegada de VIRTUAL e clique físico na abertura do recibo.
Capa sugerida para o X: o quadro de 0:35, com as duas transferências e o endereço curto.

## Revisão (08/12/2026, 23:30)
- O MP4 foi renderizado de novo: em 0:18.6–0:19.1, 0:24.1–0:24.7 e 0:49.1–0:49.7 apareciam quadros da emenda do loop da Mandy (rosto duplicado). Agora os loops tocam só os quadros 13 a 132, em vai e volta.
- Áudio, legendas, SRT e TXT não mudaram. Verificação refeita: 54,000 s, 1620 quadros, −15,1 LUFS, −1,5 dBTP, tudo OK.
