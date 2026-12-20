# Os curtas aprovados (`out/nexora-cinco/`)

Todos têm `ROTEIRO.md` (tabela completa e comandos), `timeline.py`, `film.html`, `music.py`, o mp4 e o `.X.txt`. Quando uma
cena nova parecer com uma destas, copie o trecho do `film.html` e adapte. É mais rápido e já está testado.

## w16-tokens · NEXORA Top Tokens (14,5 s, sem fala): A REFERÊNCIA

"Ficou perfeito: rápido, com batidas sincronizadas e animações fluidas."
- 0–1: logo, TOP TOKENS.
- 1–3,5: mapa de tokens + RADAR (#1 a #5 com etiquetas de momento), busca digitando, trava no $TOKEN A com fichas, clique em
  OPEN GALAXY e zoom brusco.
- 3,5–8: galáxia do token, com 12 carteiras saindo do centro (linha dourada = segura, tracejada = negociou), anel 2 e ficha
  acendendo na batida; clique na carteira #4 e cartão.
- 8–11: abre o B, o C e o D, um por segundo. As carteiras repetidas deslizam e a #4 fica parada no mesmo lugar.
- 11: a rede.
- 12: OPEN. CONNECT. FOLLOW.

Peças para copiar:
- `holdLine` (ligação dourada com pulso andando × tracejada correndo);
- `wlabel`;
- `tokBubble` com anel da cor do momento;
- `mapCam` (câmera que abre, empurra e trava);
- campo de bolhas sorteado sem encostar;
- carteiras que **deslizam** de uma galáxia para a outra (a continuidade é o que deixa a queda fluida).

## w14-buy · Find · Check · Buy (14,5 s, sem fala)

O primeiro do estilo ("muito rápido, muito dinâmico… objetivo, fácil, claro"). Ele mostra o fluxo de trabalho:
1. procurar a carteira (galáxia, busca, radar, trava na #1);
2. a ficha (anel da nota contando);
3. checar o token: gráfico, 6 checagens, carimbo PASSED THE FILTER, botão BUY ON ALTCOINIST, "CA COPIED";
4. o celular em 3D: colar o CA no bot, Buy 0.05 ETH, Buy confirmed, BOUGHT ✓ com partículas;
5. NEXORA × Altcoinist.

Peças para copiar:
- anel da nota contando (`ringArc`);
- gráfico de linha;
- lista de checagens;
- teclado e cartão do bot no celular;
- assinatura com logo de parceiro.

## w15-cabals · NEXORA Cabals, versão de teste (15,5 s, com fala)

Sequência: arquivos de casos (busca, varredura, 7 casos, trava no CABALA-HOOD-007), quadro de detetive (6 carteiras, fios
vermelhos e dourados), pistas na linha do tempo e carimbo SUSPECT. Depois a Mandy de busto ao lado do cartão NEXORA CABALS ·
BETA diz "Heads up: NEXORA Cabals is still a test. We're improving it every day.", com a palavra "test" acendendo em vermelho e
o carimbo TEST. Assinatura com o carimbo TEST VERSION.

Peças para copiar:
- `mandyScene` (Mandy de busto subindo do pé da tela, holofote, barras de fala);
- `subtitle` com uma palavra destacada;
- quadro de detetive com fios;
- linha do tempo com trilhas.

## w17-fomo · Mandy on FOMO (15,5 s, com fala)

Sequência:
1. site e menu (trava no 04 MANDY FOMO, clique);
2. o cartão do site: retrato redondo animado, o balão acendendo "My signals go out on FOMO. Come in and follow me." e o botão
   grande do FOMO;
3. celular: perfil, Follow → Following ✓ e 3 sinais fictícios;
4. compra: folha 0.05 ETH → Confirm → Bought on FOMO;
5. aba Community com o aviso fixado da Mandy;
6. SIGNALS. BUY. FOLLOW.

Peças para copiar:
- `siteScene` (o menu do site com trava e cursor; também está no modelo);
- `cardScene` (retrato redondo + balão karaokê);
- `fingerPath`/`keysAt` (dedo que anda por vários pontos no celular);
- folha de compra;
- feed de comentários.

## w18-telegram · NEXORA on Telegram (15,5 s, fala no fim)

Sequência:
1. o site com a faixa de quadrados X · Pons · Telegram · Dex (trava no Telegram, zoom até o azul encher a tela);
2. página do grupo t.me/nexoraaipons, JOIN → Joined ✓;
3. o chat: avisos da NEXORA, incluindo "Radar update: 39 of 482 tokens passed the filter.";
4. a comunidade conversando, com resposta citada e curtidas;
5. mensagem com botões de link;
6. assinatura com o retrato da Mandy dizendo "Join us on Telegram. See you there.".

Peças para copiar:
- ícones em `Path2D` (`icon`, `tgCircle`);
- `wrap` (quebra de linha por largura);
- `buildChat`/`chatMsg` (balões de chat com nome, hora, citação e reação);
- a faixa de quadrados do site.

## O que se repete em todos (e por isso está no modelo)

- Abertura `logoIntro` com a TAG.
- Corte em 1,0.
- Clique com zoom brusco no fim do 1º ato.
- `stepHead` numerado nos atos.
- Carimbo ou "✓" grande no clímax de cada ato.
- Silêncio 7,75–8.
- Chicote antes da assinatura.
- `endWords` com 3 palavras: a última em dourado ou na cor do parceiro.
- Rodapé com @nexora_Pons e os avisos.
- Selo de simulação no canto.
