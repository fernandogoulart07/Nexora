# Peças prontas (`out/nexora-cinco/common/lib.js` e `short.js`)

O `film.html` carrega os dois nessa ordem e depois define `R(t)` e `init()`. A tela tem 1920×1080 e `X` é o contexto atual
(trocado por `on(ctx, fn)`). O `shortR` desenha a cena num canvas fora da tela e depois aplica a pós.

## Regras do quadro

- **`R(t)` é função pura do tempo.** Os quadros são gravados fora de ordem, em 3 processos paralelos. Nada de estado que
  acumula entre quadros, e nada de `Math.random()`: use `rnd(semente)` (determinístico) e, para variar por quadro,
  `rnd(FR(t) * 7 + 3)`.
- **Tempos sempre de `E`** (o `tl.json`). Escreva `seg(t, E.lock, E.lock + .2)`, não `seg(t, 2.0, 2.2)`, para o roteiro
  poder mudar sem caçar números.
- **Câmera:** `X.save(); X.translate(960, 540); X.scale(s, s); X.translate(-fx, -fy); … X.restore()`. Um ponto (x, y) da cena
  vai para a tela em `960 + (x - fx) * s`, `540 + (y - fy) * s`. Use isso para pôr o cursor e os rótulos em coordenadas de tela.
- **Chicote entre cenas:** `kw = eio(seg(t, ...E.whip))`; a cena que sai em `translate(-W * kw, 0)`, a que entra em
  `translate(W * (1 - kw), 0)`. As duas são desenhadas durante o chicote.
- **Pancada de câmera:** `punch = 1 + .012 * impulse(t, t0, .12)` multiplicado na escala, a cada item que entra.

## Utilidades (lib.js)

| Função | Para quê |
|---|---|
| `clamp`, `lerp(a, b, k)`, `seg(t, a, b)` (0→1 entre a e b), `fade(t, a, b, c, d)` (entra a→b, sai c→d) | tempo e mistura |
| `eio` (cúbica entra/sai), `eout`, `eoutq` (quinta, sai rápido e assenta), `sine` | suavização |
| `rnd(seed)`, `mk(w, h)` (canvas), `fmt(v, casas)` | sorteio fixo, canvas, número |
| `txt(s, x, y, o)` → largura | texto. `o`: `a` (opacidade, **não herda**), `f` (`'BC'` condensada · `'PM'` mono, padrão · `'Inter'`), `w` (peso), `size`, `ls` (espaçamento), `align`, `base`, `c`, `mask` (0→1: o texto sobe dentro de uma janela), `glow`, `gb` |
| `measure(s, o)` | largura do texto com as mesmas opções |
| `rrect(x, y, w, h, r)` | caminho de retângulo arredondado (depois `fill`/`stroke`/`clip`) |
| `panel(x, y, w, h, a, o)` | painel de vidro do site com filete de luz no topo. `o`: `r`, `g0`, `g1`, `border`, `top` |
| `sprite(core, hi, rim)` + `glowSprite(rgb)` → registrar em `SPR.nome` e `SPR.g_nome` | esfera de vidro. Já usadas: `cob` (carteira elite, azul), `sil` (carteira, prata), `tok` (token, escura com aro dourado) |
| `bubble(kind, x, y, r, a, glow)` | desenha a esfera com brilho |
| `dot(x, y, r, cor, a)` | ponto |
| `arrow(x1, y1, x2, y2, p, o)` | linha/seta desenhada até p. `o`: `c`, `w`, `dash`, `glow`, `head: false` |
| `tap(x, y, t, t0, o)` | anel de clique |
| `background(…)`, `vignette(a)` | fundo e vinheta (o `shortR` já põe a vinheta) |
| `lockup(t, t0, t1, y, o)` | NEXORA + AI WALLET INTELLIGENCE (assinatura antiga) |
| `mandy(pose, t, sh, o)` | Mandy de busto com luz de recorte. `o`: `s`, `ax`, `ay` (âncora no recorte), `sx`, `sy` (onde a âncora fica), `a`, `rim`, `rimc`, `spot`. Exemplo no `w15-cabals` (`mandyScene`) |
| `framePath(pose, i)`, `shotFrame(sh, t)`, `IMG` | quadro do loop (`IMG.get(framePath('present', shotFrame(SHOTS[0], t)))`) |

## Peças dos curtas (short.js)

| Função | Para quê |
|---|---|
| Cores `ALTG` (verde), `GOLD`, `VIO`, `RED`, `CYAN`, `DIM`, `HAIR`; `hexA('#rrggbb', a)` | paleta |
| `ein` (entra devagar), `eback` (passa e volta), `pop(t, t0, d)` (escala com mola, 0 antes de t0), `impulse(t, t0, tau)`, `bump(t, a, b, p)`, `FR(t)` (número do quadro) | movimento |
| `k$(v)` | dinheiro curto ($84K, $1.2M) |
| `logoIntro(t, sub, o)` | abertura 0–1 s: risco anamórfico, NEXORA com glitch, TAG e subtítulo, atravessa no `E.zoom1`. `o`: `tag`, `tagY`, `tags`, `tagls`, `tagc`, `subY`, `rgb` |
| `shortBg(t, rgb, hx, hy, k, cols)` | fundo com brilho no ponto (hx, hy) e bokeh com paralaxe |
| `stepHead(t, t0, t1, num, título, sub, cor, x, y)` | título de etapa: número vazado grande + nome com máscara + traço |
| `cursorTo(t, x0, y0, x1, y1, ta, tb, tclique, tsai, cor)` | cursor que vai e clica (com anel) |
| `chip(x, y, rótulo, valor, a, o)` → largura | ficha rótulo/valor |
| `pill(cx, cy, rótulo, a, cor, o)` → largura | etiqueta arredondada centrada (NEW LAUNCH, BETA…) |
| `checkMark(x, y, k, cor, r)` | ✓ que se desenha com k |
| `stamp(cx, cy, texto, cor, ks, a, o)` | carimbo que bate (ks 0→1 em ~0,14 s). `o`: `size`, `rot`, `double`, `from` |
| `toast(t, t0, t1, x, y, rótulo, valor, cor, w)` | aviso flutuante ("CA COPIED") |
| `burst(t, t0, cx, cy, cores, semente, o)` | partículas + onda de choque. `o`: `d`, `n`, `rx`, `ry`, `ring` |
| `ringArc(cx, cy, r, p, a, cor, w)` | anel de progresso (nota contando) |
| `endWords(t, palavras, tempos, cores, y, o)` | as 3 palavras da assinatura, uma por batida |
| `lightSweep(t, t0, t1, y, h)` | brilho que atravessa. Tem bordas duras em cima e embaixo: recorte num painel (`rrect` + `clip`) e cubra a altura toda |
| `simTag(t, a0, a1, rótulo)` | selo ILLUSTRATIVE SIMULATION no canto |
| `phoneShell(t, o, screen)` + `phonePlace(t, cx, cy, t0, t1, punch, fn)` | celular estilizado (440×880) que entra em "3D". `screen(sx, sy, sw, sh)` desenha o conteúdo já recortado; `o.head` o cabeçalho. Exemplos no `w14-buy`, `w17-fomo`, `w18-telegram` |
| `finger(t, x, y, ta, tb, ttoque, tsai, cor)` | dedo tocando na tela do celular |
| `avatar(img, x, y, r, anel)`, `msgBubble(…)` | avatar e balão de chat |
| `loadFace()` → `MFACE` | rosto parado da Mandy (300×300) |
| `loadBitmap(caminho)` | imagem (logo de parceiro: copie de `scripts/brand/` para a pasta do curta) |
| `shortR(t, cena, post)` | o quadro inteiro. `post(t)` desenha por cima da pós (legenda queimada) |
| `initShort()` | fontes, bokeh e granulado (chame no começo do `init`) |

## Pós: o objeto `FX` (global, montado no `init` do modelo)

```js
FX = {
  flash: [[t, força]],               // clarão branco no corte (≈.3 nas batidas, .8–.85 nos cortes grandes)
  zoom: [[a, b, força]],             // zoom brusco com desfoque radial de a até b (o corte cai em b)
  whip: [[a, b]],                    // chicote: desfoque horizontal (combine com o translate das cenas)
  glitch: [[t, força]],              // faixas deslocadas por ~0,1 s
  leak: [[t, 'r,g,b', direção, força]],   // vazamento de luz atravessando
  gcols: ['#2445ff', '#ffc56e'],     // cores das faixas do glitch
};
```

Os tremores (com aberração cromática) vêm de `TL.hits` (`HITS` no `timeline.py`). Os primeiros 0,38 s têm glitch de abertura
e o fim escurece em 0,35 s sozinhos.

## Ícones e logos já usados

- Telegram, X e coração em `Path2D` (SVG de 24 px): `w18-telegram/film.html` (`P_TG`, `P_X`, `P_HEART`, `icon()`).
- Símbolo e nome do FOMO: `w17-fomo` (`fomoLogo`). Pons e DEX Screener: `w18-telegram` (`lp_pons.png`, `dexscreener.png`).
  Altcoinist: `w14-buy/altcoinist.png`.
- O desenho do site está em `index.html` e `scripts/*.py`. Antes de desenhar uma tela do site, leia o trecho dela para copiar
  os textos e a ordem de verdade.
