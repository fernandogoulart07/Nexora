# NEXORA · trio de filmes da Mandy (Base, Robinhood Chain, Cabals)

Três filmes independentes, cada um com MP4, SRT em inglês e TXT do post para o X:

| Pasta | Filme | Duração |
|---|---|---|
| `f1-swap/` | Follow the Swap · swap de $VIRTUAL na Base | 54 s · 1.620 quadros |
| `f2-pool/` | Inside the Pool · PONS/WETH na Robinhood Chain | 50 s · 1.500 quadros |
| `f3-cabals/` | Cabals · prévia de conceito com dados simulados | 62 s · 1.860 quadros |
| `f3-cabals-pt/` | Cabals em português do Brasil (voz da Mandy PT: Raquel convertida para Jessica, legenda pt-BR) | 62 s · 1.860 quadros |

## Como refazer (de dentro desta pasta)
1. Crie os links `mandy`, `fonts`, `data` e `assets`, apontando para `../nexora-mandy-film/`. Os quadros da Mandy saem de `mandy_extract.py`.
2. Voz: `python3 common/vo.py FILME [cenas] --tag=x --speed=y`. A chave da ElevenLabs vem do proxy do ambiente. Confira com `common/vo_check.py` e monte com `common/vo_build.py FILME`.
3. Timeline e legendas: `python3 FILME/timeline.py` gera `tl.json` e o `.en.srt`.
4. Trilha e mixagem: `python3 FILME/music.py`, com alvo de −15 LUFS e pico verdadeiro de no máximo −1 dBTP.
5. Imagem: suba o servidor com `python3 -m http.server 8151` (aqui mesmo) e rode `common/render_all.sh FILME`.
6. Verificação: `python3 common/verify.py FILME t1,t2,…`.

### Versão em português (`f3-cabals-pt/`)
- `film.html`, `music.py` e a fixture são links para `../f3-cabals/`; o idioma vem do `tl.json` (`LANG = 'pt'` no `script.py`) e troca os textos da tela pelo dicionário `PT` do `film.html`.
- A voz PT é gravada pela Raquel e convertida para a Jessica (`VOICE['sts']` no `script.py`); o `vo_check.py` confere em português.
- A legenda sai como `.pt-BR.srt`, e o MP4 marca áudio e legenda como `por`.

Cada `NOTA-DE-ENTREGA.md` traz as tomadas, os dados conferidos e os trechos que dependem de um take com boca (versão narrada).
