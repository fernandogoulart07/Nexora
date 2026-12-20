# Trilha, efeitos e fala

## A trilha (`music.py`, sobre `out/nexora-cinco/common/short_music.py`)

```python
M = Track(D, seed=N)          # lê tl.json (E, sfx, words, vo); bpm=120 → M.beat .5, M.bar 2, M.s16 .125
M.place(barramento, sinal, t, pan=0, gain=1)
M.kick(t, g) · M.boom(t, g)   # o bumbo também comanda o "pump" dos acordes largos
M.pads(spans, abertura_pts, volume_pts)   # spans = [(t0, t1, notas)] encostados; pontos = [(t, valor)]
M.gap(a, b)                   # silêncio seco (o vácuo antes da queda)
M.finish(ref=(a, b))          # grava audio/mix.wav: −14 LUFS, pico ≤ −1 dBTP; ref = trecho cheio usado para o nível
```

- **Barramentos:** `M.music` (bateria, baixo, lead), `M.pl` (plucks e sinos, com eco pingue-pongue), `M.wide` (acordes largos,
  com pump e eco curto).
- **Instrumentos:**
  - `spluck(m, d, dec, bright)` pluck;
  - `bell(m, d, bright)` sino;
  - `lead(m, d, glide_from)` lead com vibrato;
  - `supersaw(notas, d)` acorde largo;
  - `sub(freq, d, dec)` baixo;
  - `clap()`, `snare(g)`, `rim()`, `chat(g, d, dec, fc)` chimbal fechado, `ohat()` aberto;
  - `bass_slide(m0, m1, d)`, `boom(d, f0)` impacto grave;
  - `lp`/`hp`/`bp` filtros.
  - `note(m)` converte MIDI para Hz (Lá 440 = 69).
- **Variáveis de ambiente** (raramente): `LUFS` (−14), `MUS` (nível da música, 0,022 = rádio do site), `VOZ` (voz 5 dB acima
  da música cheia).
- O `finish` imprime "efeito − música" de cada efeito e "voz − música" da fala. Confira que nenhum efeito sumiu: o swoosh fica
  naturalmente abaixo, mas um `metal` a −10 dB some.

### A forma (vale para todos)

intro com arpejo (0–1) → groove (bumbo 4/4, palma no 4, chimbal, baixo, riff de pluck em síncope; um sino por informação
que entra) → build (o bumbo sai, rufo acelerando, baixo subindo) → **silêncio seco de 0,25 s** → queda (um acorde novo por
item, acordes largos com pump, palmas no 2 e no 4, tema do lead, sino por item) → assinatura (acorde final com 7ª maior e
9ª, um sino em cada palavra, fade). Por baixo da fala, deixe o arranjo vazio (sem riff nem lead). A música abaixa sozinha
como no site (0,55 → 0,2).

### Original e diferente a cada curta

Já usados: não repita a mesma combinação de progressão + riff + tema.

| Curta | Tonalidade e progressão | Fim |
|---|---|---|
| w14-buy | Lá menor, Am · F · C · G | Dó maior |
| w15-cabals | Lá menor harmônico, Am · F · Dm · E (investigação) | Lá menor com 9ª |
| w16-tokens | Lá menor, Am · F · C · G, riff e tema novos (o modelo) | Dó maior com 9ª |
| w17-fomo | Dó maior, C · G · Am · F (amigável) | Dó com 7ª maior e 9ª |
| w18-telegram | Dó maior, F · Am · G · C (aberta, para cima) | Fá com 7ª maior e 9ª |

Lá e Dó combinam com os efeitos do site: pulse e rise em 55 Hz, chime em Dó maior, swell em Dó com 7ª maior. O clima segue o
assunto: tenso e menor para investigação, maior e claro para comunidade e compra. Troque também o padrão `RIFF` (16
semicolcheias) e as notas do `THEME`.

## Os 13 efeitos do site (`out/nexora-cinco/f5-filter/sfx/audio/sfx/NOME.f32`)

Gravados com o master do site e tocados no volume relativo real. No `timeline.py`: `dict(t=…, k='nome')`. Um `g` menor que 1
só serve para tirar uma sobra, nunca para aumentar.

| Efeito | Duração | Pico | Nível | Uso |
|---|---|---|---|---|
| `pulse` | 2,6 s | 0,11 s | forte | abertura (t = 0) e o começo da queda |
| `swoosh` | 1,5 s | 0,23 s | baixo | antes de corte, zoom ou chicote. Comece 0,24 s antes para o pico cair no corte, ou no início de um zoom de 0,5 s |
| `token` | 1,5 s | 0,15 s | médio | trava, seleção, item que acende, toque no celular |
| `wallet` | 1,5 s | 0,05 s | médio-forte | impacto na entrada de uma cena, carimbo, item novo na queda |
| `rise` | 4,0 s | 1,86 s | forte | subida do build. Comece em queda − 1,86 s para o pico cair na queda |
| `swell` | 6,0 s | 3,0 s | baixo | entrada da assinatura |
| `chime` | 4,5 s | 0,16 s | médio-forte | sucesso: compra confirmada, entrou no grupo |
| `rev` | 1,5 s | 0,41 s | médio | fechar, voltar |
| `err` | 1,5 s | 0,14 s | baixo | erro, reprovado (token fora do filtro) |
| `hum` | 6,0 s | 3,5 s | médio | zumbido grave de fundo (quase nunca) |
| `metal` | 1,5 s | 0,05 s | muito baixo | some debaixo da música: prefira `wallet` ou `token` |
| `tick`, `blip` | 1,5 s | — | inaudível na mistura | o clique do botão e o "blip" da fala no site; não adiantam no curta |

O ritmo típico é de 12 a 17 efeitos em 15 s, um por evento importante. Não ponha efeito em toda batida: a bateria já marca.

## A fala da Mandy (opcional)

- **Gravar:** `python3 out/nexora-cinco/common/short_vo.py PASTA "Texto curto." --tag=a`. Voz Brittney (`kPzsL2i3teMYv0FxEYQ6`,
  `eleven_multilingual_v2`), com o tempo de cada palavra. Gera `audio/vo_a.mp3`, `audio/vo_a.wav` e `audio/vo_a.json`. A chave
  vem pelo proxy: nunca peça chave no chat. Outra tomada: `--tag=b --seed=4202`.
- **Custo:** cerca de 1 crédito por caractere. A conta é do plano Creator e já estava perto do limite do mês em 19/12: uma
  frase, poucas tomadas.
- **Tamanho:** 2 a 3 s, uma ou duas frases curtas. O `short_srt.py` quebra a legenda a cada ponto.
- **No `timeline.py` do modelo:** `VO_TAKE = 'a'` e `VO_AT` (o curta passa a ter 15,5 s). Depois rode `python3 timeline.py` e
  `python3 ../common/short_srt.py .`. O vídeo leva a fala queimada na imagem (`subtitle` do modelo, a palavra acende quando é
  dita) e uma faixa de legenda (`audio/subs.srt`, mov_text, inglês).
- **Onde já foi usada:** aviso de teste no meio (w15, 8,0–13,0, com a Mandy de busto ao lado de um cartão), apresentação num
  cartão do site (w17, 3,15 s, balão que acende) e chamada no fim (w18, 12,75 s, retrato redondo; é o que o modelo faz).
