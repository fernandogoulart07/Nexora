# __TITULO__ (__DUR__ s, 16:9, inglês)

Curta no estilo do `w16-tokens` (skill `af-120b-short`). Pedido do dono: "…". Dados simulados, com o selo
ILLUSTRATIVE SIMULATION no canto.

| Tempo | Cena |
|---|---|
| 0–1 | NEXORA com glitch, __TAG__ em dourado, subtítulo |
| 1–3,5 | o site: menu, trava no item, clique e zoom brusco |
| 3,5–8 | 01 …: a função por dentro, uma informação por batida, carimbo em 6,5, zoom brusco em 7,75 |
| 8–12 | queda: uma coisa nova por segundo (8, 9, 10) e a rede em 11 |
| 12–fim | NEXORA __TAG__ · TRÊS. PALAVRAS. AQUI. · rodapé com o aviso |

- `timeline.py` → `tl.json`; `film.html` (cenas; `../common/lib.js` + `../common/short.js`); `music.py` (arranjo; base em
  `../common/short_music.py`), efeitos só do site, −14 LUFS.
- Render (servidor na porta 8161 em `out/nexora-cinco`):
  `common/render_short.sh __PASTA__ __NOME__ "__TITULO__"`; conferir com
  `python3 common/verify.py __PASTA__ 0.5,2.6,4.6,6.8,8.5,9.5,10.5,11.6,13.6`.
- Legenda do post: `__NOME__.X.txt`.
