# Identidade dos vídeos do SITE (versão 1, 23/12/2026, em teste com o dono)

Pedido do dono: vídeo sobre o site usa a identidade do site. **Jazz, máfia, detetive e preto com fogo laranja são só do MANDY FILES.**

| | SITE | MANDY FILES |
|---|---|---|
| Clima | jogo de videogame AAA, menu, fases, placar | filme de máfia, investigação |
| Cor | azul-marinho quase preto + cobalto | preto, âmbar, persiana |
| Música | clássica, 8-bit, lo-fi, eletrônica do rádio do site | jazz |
| Mandy | a pré-renderizada do site (moletom azul), ou sem ela | a detetive 3D |

## O que não muda
- **Cores** (`K.C` no `kit.js`): fundo `#03050d`, cobalto `#2445ff` / `#4f6dff`, gelo `#a8b9ff`, prata `#c8d0e0`, branco `#eef2ff`. Vermelho `#ff4a60` só
  para reprovado; verde só para a Robinhood ou quem passou; dourado só num detalhe pequeno.
- **Letras:** Barlow Condensed 800 (títulos em 3D, com corpo cobalto e frente de metal), 300 bem espaçada (NEXORA e títulos de menu), IBM Plex Mono (dados).
- **Palco:** horizonte aceso, grade no chão, anéis, feixe de luz, reflexo no chão, mapa de bolhas de vidro ao fundo.
- **Linguagem de jogo:** menu com opções, "segure para começar", fases, placar, cantos de HUD. Uma ideia de jogo por vídeo.
- **Movimento (After Effects):** cortes na batida, câmera que empurra na troca com borrão de movimento, meia batida de vazio antes da pancada, brilho e
  risco de lente azuis. Poucas palavras por tela.
- **Música:** o tema de 5 notas da NEXORA (lá-ré-mi-fá-lá) abre e fecha todo vídeo, em qualquer estilo. Efeitos: os do site, baixos.
- **Fim:** logo NEXORA no feixe, "AI WALLET INTELLIGENCE", site e X.
- **Dados:** só números reais, com a data na tela. Nunca cortes nem pesos do método (Fase V). Passar no filtro não é sinal de compra.

## Três modos
1. **Com a Mandy** (imagem do site, luz azul de um lado e prata do outro). 2. **Sem a Mandy**, só palco e dados. 3. **Mostrando o site** em telas de
vidro no palco. O 1º teste mistura 1 e 2.

## Arquivos
- `kit.js`: o palco, letras 3D, bolhas, painéis, Mandy, faíscas e lente, para qualquer vídeo. `lib/three.js` = three 0.170 empacotado.
- `filter.js` + `data.json`: vídeo SURVIVE THE FILTER (22,5 s, 96 BPM), 398 tokens do radar de 20/12/2026: mercado −355, contrato −14, negociadores −2,
  dev −8, passaram 19 (cada token conta na primeira fase em que falhou). É a leitura daquele dia, anterior às regras de liquidez de 22/12.
- `score.py aaa|8bit|lofi`: as três trilhas com o mesmo tema; `MONTA` escolhe os trechos para a duração do vídeo.
- Gravar: `export NXV_WORK=PASTA; ./mandy.sh; node render_sfx.js tick blip swell chime rev pulse token wallet swoosh; python3 score.py aaa;
  node rec.js preview en 8,15 (batidas); node rec.js video en; ./som.sh en aaa`. Precisa de `apt install fluidsynth musescore-general-soundfont` e
  `pip install scipy mido`.

- [ ] O dono escolher a trilha padrão (clássica, 8-bit ou lo-fi) e aprovar a identidade.

## 2º vídeo: KING OF THE HILL (23/12/2026)
- O top 10 ao vivo como rei do morro: 24 s, 120 BPM, só em inglês (pedido do dono: "videos somente em ingles"). `top10.js` + `top10.json` (histórico real do `radar/top10.json`: 14 mudanças em 63 minutos).
- Trilha nova `score_top10.py barroco`: cravo e violinos em círculo de quintas + batida de videogame; na rebobinada a própria música toca ao contrário.
- Gravar: `FILM=top10 NXV_WORK=PASTA node rec.js video en` e juntar com `mix-barroco.wav` (ou `trilhas/barroco.m4a`).
- Token que sai por falta de volume fica azul-gelo com "under watch", nunca vermelho (regra do dono de 23/12).

## KING OF THE HILL refeito (23/12/2026)
O dono sobre a 1ª versão: "o contraste das letras pouco visíveis, e ele ficou confuso… cores mais em harmonia, letras mais legíveis, ritmo um pouco mais lento, e a ordem mais clara". O que muda no padrão:
- **Texto importante nunca em 3D nem com brilho por cima:** letra chapada, branca ou amarela, sobre painel escuro, desenhada por cima da lente (HUD).
- **Ordem = lista de cima para baixo com número.** Uma mudança por vez (sai → a fila anda → entra) e uma frase dizendo o que aconteceu. Quem sai vai para um lugar visível, com o motivo.
- **Cores:** azul-marinho, cobalto, branco e **luzes amarelas** (regra do dono, 23/12). Amarelo também marca o que acabou de entrar.
- `koth.js` (lista) e `koth16.js` (16 bits, 480×270 ampliado 4×, Mandy em pixel art de `sprites/`), mesmos dados `koth.json`, 96 BPM, 38,75 s. Som: `score_koth.py hd|16bit`. Gravar: `FILM=koth|koth16 NXV_WORK=PASTA node rec.js video en`.
