---
name: af-120b-short
description: >-
  Makes NEXORA short videos in the style the owner approved: the 14.5 s "Top Tokens" short. The format is 16:9, 14 to 16 s,
  in English. Every cut lands on a 120 BPM beat. Animation is fluid canvas work with After Effects-style post (crash zoom,
  whip pan, glitch, flash, light leak). Music is original and synthesized. Sound effects are only the site's real ones, at
  their real volume. Mandy can optionally speak, with subtitles. The post caption comes in 3 paragraphs, English then
  Portuguese. Use this skill whenever the owner asks for a video, short, reel, teaser, clip, ad or "mais um desses", for
  "um vídeo no estilo do vídeo 2" (in the style of video 2), or for a video showing any site feature or page (Cabals,
  tokens, wallets, radar, FOMO, Telegram, radio, roadmap, Mandy terminal…). This applies even if he doesn't say "short"
  and even if he asks for several videos in a row. Do not use it for the long cinematic film with Grok shots, nor for
  Mandy loop animations (Fase M).
---

# Curta NEXORA (estilo "Top Tokens")

Comando: **`/af-120b-short`** (AF = efeitos de After Effects, 120b = grade de 120 BPM). O que vier depois do comando é o
pedido do dono (ex.: `/af-120b-short NEXORA FM`). Também entra sozinha quando ele pede um vídeo nesse estilo.

**Precisa do repositório `fernandogoulart07/nexora` aberto na sessão** (fontes, efeitos, Mandy e o motor de gravação estão
lá). A skill pode estar no repositório (`.claude/skills/af-120b-short`) ou instalada pela conta do Claude: os scripts
ficam na pasta desta skill (a "Base directory" mostrada quando ela abre; abaixo, `<pasta-da-skill>`) e acham o
repositório sozinhos (`scripts/raiz.sh`). Sem o repositório (por exemplo no chat do claude.ai), diga ao dono que o curta
só sai numa sessão do Claude Code com o repositório da NEXORA e ofereça o roteiro e a legenda.

O dono aprovou este formato com estas palavras: "O negócio aqui piscou na tela, correndo, mostrou o vídeo… Foi muito rápido,
muito dinâmico. Ficou objetivo, fácil, claro". Sobre o vídeo 2 (`out/nexora-cinco/w16-tokens`): "ficou perfeito, ele ficou
rápido, com batidas sincronizadas e animações fluidas". Esse vídeo é a referência. Quando bater dúvida, abra o `film.html`, o
`timeline.py` e o `music.py` dele e faça igual.

O que faz o estilo funcionar, e por quê:
- **Tudo cai na batida.** A grade é de 120 BPM: uma batida = 0,5 s, um compasso = 2 s. Cortes, clarões, carimbos, itens que
  entram e efeitos sonoros caem numa batida ou meia batida. A imagem e o som leem os tempos do mesmo `tl.json`. É isso que dá a
  sensação de "batidas sincronizadas". Ao mudar um tempo no `timeline.py`, a cena, a pós, a trilha e os efeitos andam juntos.
- **Nada fica parado.** Algo novo aparece a cada 0,25 a 0,5 s. A câmera nunca para (empurrão lento + estalo nas pancadas) e
  nenhuma tela fica mais de 1 s igual. Mesmo assim, cada tela diz uma coisa só, com texto curto e grande.
- **O vácuo antes da queda.** Um silêncio seco de 0,25 s (7,75 a 8,0) com zoom brusco antes da queda faz o clímax bater forte.
- **Uma história de usuário.** A pessoa entra no site, acha a função, abre e vê o que ela faz. No fim, a assinatura com 3
  palavras. Clara para quem nunca viu a NEXORA.

## Formato

1920×1080, 30 qps, H.264 (Rec.709, CRF 15) + AAC 48 kHz, −14 LUFS e pico ≤ −1 dBTP, faststart. Inglês na tela. 14,5 s sem
fala e 15,5 s com fala. Nome do arquivo: `NEXORA-<Assunto>-<14|15>s.mp4`.

## Estrutura padrão (tempos do modelo)

| Tempo | O quê | Pós e som |
|---|---|---|
| 0–1 | `logoIntro`: NEXORA com glitch letra a letra, a TAG da função em dourado, subtítulo; atravessa com zoom | `pulse` em 0; `swoosh` em 0,76 (pico no corte) |
| 1–3,5 | **ato 1, o site:** o menu ou a faixa real do site; trava no item (2,0), cursor, clique (3,0) e zoom brusco (3,0–3,5) | `token` na trava, `swoosh` no zoom |
| 3,5–7,75 | **ato 2, a função por dentro:** `stepHead` "01 …", uma informação por batida (4,5 · 5,0 · 5,5 · 6,0), carimbo no início do build (6,5) | clarão + glitch no corte, `wallet` no corte e no carimbo, `rise` com pico na queda |
| 7,75–8 | zoom brusco + silêncio seco | `swoosh` |
| 8–12 | **queda:** uma coisa nova por segundo (8 · 9 · 10), a rede ou o resumo em 11; chicote em 11,75 | acorde novo por item, `pulse`/`wallet`/`token` |
| 12–fim | **assinatura:** NEXORA + TAG, 3 palavras (uma por batida: 12 · 12,5 · 13), rodapé com @nexora_Pons e aviso | `swell` em 12 |

A estrutura é um ponto de partida, não uma jaula. Os curtas aprovados variam: o FOMO tem cartão com a Mandy falando e
celular, o Telegram tem um chat inteiro, o Cabals tem quadro de detetive. O que se mantém: abertura de 1 s, corte na
batida, ~4 atos de 2 a 4,5 s, silêncio antes da queda e assinatura de 2,5 a 3,5 s. Veja `references/exemplos.md`.

## Fluxo de trabalho

Tudo acontece em `out/nexora-cinco/` (o `film.html` carrega `../common/lib.js`, `../common/short.js`, `../fonts/` e
`../mandy/`). Os caminhos abaixo partem da raiz do repositório.

0. **Preparar (uma vez por sessão):** `bash <pasta-da-skill>/scripts/preparar.sh`. Os 13 efeitos sonoros do site e os quadros
   da Mandy não vão para o git; o script gera o que faltar a partir do `index.html` e dos loops do site (~30 s; se já existem,
   não refaz). Sem isso o `music.py` para sem os efeitos e a fala da Mandy sai sem o retrato.
1. **Roteiro.** Decida a história em 4 atos e os textos (curtos, em inglês). Se o pedido estiver claro, não pergunte nada:
   o dono gosta de receber pronto. Dados fictícios ($TOKEN A, 0x91ad…07ce) com selo de simulação. O que for real (o "39 de
   482" do radar de 19/12, @nexora_Pons, t.me/nexoraaipons, menu 03 CABALS / 04 MANDY FOMO) pode aparecer.
2. **Pasta nova:** `bash <pasta-da-skill>/scripts/novo_curta.sh wNN-nome "NEXORA · Título" NEXORA-Nome-14s TAG`.
   Use o próximo número livre (`ls out/nexora-cinco | grep '^w'`). O script copia o modelo (`template/`), põe uma semente
   própria e roda o `timeline.py`.
3. **Tempos:** edite `timeline.py` (E = momentos, HITS = tremidas, SFX = efeitos do site) e rode `python3 timeline.py`. A
   tabela de efeitos e onde cai o pico de cada um está em `references/trilha.md`.
4. **Cenas:** reescreva as cenas do `film.html` para a função do vídeo. Comece pelo modelo e copie peças dos curtas aprovados.
   As peças prontas (texto, painel, bolha, carimbo, cursor, celular, logo, palavras finais…) estão em `references/pecas.md`.
   Leia a seção de armadilhas antes de escrever.
5. **Prévias:** `bash <pasta-da-skill>/scripts/previa.sh wNN-nome 0.5,1.6,2.4,2.95,3.3,3.7,4.8,6.0,6.7,7.85,8.3,9.4,10.4,11.3,11.85,12.4,13.3,14.2`
   e abra as folhas (`prev/folha_*.jpg`) com o Read. Confira sempre:
   - texto sobre texto;
   - quadro vazio ou preto nas transições (olhe 0,1 s antes e 0,05 s depois de cada corte, zoom e chicote);
   - o que está fora da tela;
   - se cada tela se lê em meio segundo.
   Repita até ficar limpo.
6. **Fala (opcional).** A Mandy fala uma frase curta, de 2 a 3 s: um aviso ("This is a test version") ou uma chamada ("Join us
   on Telegram. See you there.").
   - Grave com `python3 out/nexora-cinco/common/short_vo.py out/nexora-cinco/wNN-nome "Texto." --tag=a`.
   - Ponha `VO_TAKE = 'a'` e o `VO_AT` no `timeline.py` e rode `python3 timeline.py`.
   - Rode `python3 ../common/short_srt.py .` dentro da pasta.
   - A voz custa crédito da ElevenLabs (~1 caractere = 1 crédito; a conta já está perto do limite do mês): uma frase, uma
     tomada, e só refaça se a primeira sair ruim.
7. **Trilha:** `python3 music.py` (≈20 s). Ela tem de ser **original e diferente** das outras: troque a progressão, o riff e o
   tema; mantenha a forma. Detalhes em `references/trilha.md`.
8. **Gravar:**
   - `cd out/nexora-cinco && bash common/render_short.sh wNN-nome NOME "NEXORA · Título"` (3 partes em paralelo, ~3–6 min;
     rode em segundo plano). Precisa do servidor: `<pasta-da-skill>/scripts/servidor.sh`. O `render_short.sh ... mux` só junta o som de novo.
   - Depois: `python3 common/verify.py wNN-nome 0.5,3.3,6.7,8.3,11.3,13.8`. Todas as linhas têm de dar OK.
   - Abra os quadros de `verify/` com o Read.
9. **Legenda do post:** grave `NOME.X.txt` no formato de `references/legenda.md` (3 parágrafos, inglês e depois português,
   sem emojis).
10. **Fechar:**
    - Escreva o `ROTEIRO.md` (tabela tempo → cena + comandos).
    - Faça o commit da pasta (o `.gitignore` do modelo deixa de fora `out/`, `prev/`, `verify/` e os `.wav`) e o push no
      branch da sessão.
    - Mande o mp4 com o SendUserFile e ponha a legenda do post no texto da resposta, embaixo do nome do vídeo.
    - Se forem vários vídeos, mande cada um quando ficar pronto ("1 de 4: …") e as legendas juntas no fim.

## Regras que não mudam

- **Efeitos sonoros: só os do site, no volume relativo real.** São os 13 arquivos em `out/nexora-cinco/f5-filter/sfx/audio/sfx/`.
  O dono disse: "os efeitos sonoros estão muito exagerados, use os efeitos reais do site". Impactos graves e rufos são
  instrumentos da trilha, não efeitos.
- **Música original.** Nada de melodia conhecida, nem "no estilo de" uma música famosa.
- **Nunca é sinal de compra.** Use o selo `ILLUSTRATIVE SIMULATION` (`simTag`) enquanto houver dados fictícios e o aviso no
  rodapé da assinatura (NOT FINANCIAL ADVICE, e NOT A BUY SIGNAL quando o vídeo mostrar tokens).
- **O método da nota é segredo (Fase V).** Mostre a nota, a posição e "passou no filtro", nunca pesos, fórmulas ou critérios
  de ordem. O filtro de tokens pode ser descrito pelo que o site já diz em público (liquidez, volume, contrato, vendedores
  reais, dev que nunca vendeu).
- **Marcas de terceiros:** logo do FOMO só sem link de indicação. Os termos do FOMO pedem autorização por escrito para
  promoção com indicação: avise o dono. Link de bot só se já estiver verificado em `scripts/trade.py`. BNB está fora do projeto.
- **Teste é teste.** Função em beta (NEXORA Cabals) diz isso na tela e, de preferência, na voz da Mandy.
- **Telas do site:** desenhe a interface como ela é. Celulares são maquetes estilizadas: diga isso no rodapé
  ("STYLIZED MOCKUP").

## Armadilhas já pegas

- **`R(t)` só pode depender de `t`.** Os quadros são gravados fora de ordem, em 3 processos. Sem estado entre quadros e sem
  `Math.random()`: use `rnd(semente)`.
- **`txt()` não herda a opacidade.** Ele define o próprio `globalAlpha`. Um `X.globalAlpha` de fora (como o de `phonePlace`)
  não apaga o texto. Passe `a` em cada `txt` e só comece a desenhar a cena quando ela já deva estar visível. No Telegram, o
  texto do celular aparecia por cima do zoom azul.
- **Transição sem quadro vazio.** No zoom brusco e no chicote, a cena seguinte já tem de existir no quadro. Comece a desenhar
  a cena de entrada um pouco antes do corte. Confira com prévias em corte−0,1 e corte+0,05. No FOMO, o chicote em 5,9
  mostrava a tela vazia até o celular entrar.
- **A fala termina antes do clique que ela apresenta.** Ajuste o `VO_AT` para a última palavra acabar antes da ação. Com
  fala, o curta tem 15,5 s.
- **Rótulo ao lado de outra peça:** meça com `measure()` e posicione pelo fim da outra peça. Não chute o x.
- **Legenda centralizada palavra a palavra:** largura = soma das palavras + espaços. Centralize por essa soma.
- **Servidor:** o `render.js` abre `http://localhost:8161/PASTA/film.html`. Se a gravação falhar com conexão recusada, rode
  `<pasta-da-skill>/scripts/servidor.sh` (ele também sobe depois de a sessão matar o processo antigo). Não instale o Playwright de novo.
- **Quadros da Mandy:** só existe o loop `present` (busto) em `out/nexora-cinco/mandy/present/` (gerado pelo `preparar.sh`). Para o rosto redondo, use o
  recorte `drawImage(im, 130, 0, 230, 230, …)` do modelo (`portrait`). Toda tomada com a Mandy precisa estar em `SHOTS` para
  o `prep()` carregar os quadros antes.
- **Legenda velha:** sem fala, apague `audio/subs.srt` (o `timeline.py` do modelo já faz isso). Senão o vídeo sai com uma faixa
  de legenda errada.

## Referências

- `references/pecas.md`: catálogo das funções do `lib.js` e do `short.js` (assinaturas e para que servem) e o formato do `FX`.
- `references/trilha.md`: a classe `Track`, os instrumentos, a forma do arranjo, a tabela dos 13 efeitos do site (pico e uso)
  e a fala.
- `references/exemplos.md`: os 5 curtas aprovados, com o mapa de cortes e as peças que vale copiar de cada um.
- `references/legenda.md`: formato da legenda do post, com um exemplo completo.
- `template/`: o modelo que o `novo_curta.sh` copia (roda do jeito que está; foi testado com e sem fala).
- `scripts/`: `preparar.sh` (efeitos e Mandy), `novo_curta.sh` (pasta nova), `servidor.sh` (servidor da gravação),
  `previa.sh` + `folha.py` (prévias e folhas de contato) e `raiz.sh` (acha o repositório).
