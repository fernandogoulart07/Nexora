# NEXORA: tarefas para quando o servidor estiver pronto

> Documento de referência para o Claude (e para o dono do projeto) nas próximas sessões.
> Este arquivo é o `CLAUDE.md` do repositório e é lido automaticamente no início de cada sessão.
> Ele está no `.vercelignore` e não fica público no site.
> O dono do projeto fala português: responda sempre em português.
> Última atualização: 07/12/2026 (faixa do token com CA/X/Pons e item 03 ROADMAP, esperando os dados do dono; bolhas de vidro do Bubble Lab no gráfico; os dois só no link de teste; antes: fundo PALCO e animação Portal só no link de teste; vídeos BasedBot/Altcoinist prontos, botão Trade esperando os links de indicação)
>
> **DECISÃO DO DONO (01/12/2026): BNB Chain está FORA do projeto.** Não usar BNB/BSC em nada: sem wallets, tokens, cabalas, RPCs ou análises da BNB.
> **Foco: rede Elysium**, depois as outras EVM (Robinhood, Base, Ethereum). Solana fica para depois.

---

## 1. Estado atual (o que já existe)

| Item | Situação |
|---|---|
| Site | Raiz do repositório (`index.html`, `assets/`, `og.jpg`): v0.5.2 com **50 wallets reais da Elysium** (snapshot de 01/12/2026), os tokens que elas negociaram e os botões da Mandy. Estático, sem servidor. Os dados ficam embutidos no `index.html` (listas `ee`, `te`, `ne`), gerados por `scripts/build_site.py`. |
| Wallets reais | `data/nexora_wallets.json`: 50 wallets da **Elysium**, sem cabala, a partir de 24.000 trades públicos (80 pools). `data/nexora_cabals.json`: 92 grupos (1.246 wallets). `data/nexora_reserve.json`: reserva para a rotação. Robinhood e Base foram coletadas mas ainda não entraram. |
| Repositório GitHub | `fernandogoulart07/nexora`, branch `main`. A **Vercel está conectada**: cada push no `main` publica sozinho em segundos. |
| Site público | **https://nexora-nu-ruby-30.vercel.app** (também `nexora-fernandogoulart07s-projects.vercel.app`) |
| Próximo passo | Ligar o servidor (seção 2) para atualizar em tempo real; tokens do Top 50 por saldo atual (Fase G). |

---

## 2. Pré-requisitos (você faz)

- [x] Criar o repositório **`nexora`**
- [ ] Apagar `wojack` e `Dromedary` (Settings → Danger Zone), se ainda quiser
- [x] Conectar o repositório na **Vercel** (feito: cada push no `main` publica sozinho)
- [ ] Criar contas e me passar as chaves pelo formulário seguro (nunca pelo chat):
  - [ ] **Moralis** (recomendado): tokens de cada wallet com preço e liquidez, histórico de compras/vendas decodificado, Base/Ethereum + Solana. Nome da variável na Vercel: `MORALIS_API_KEY`
  - [ ] (alternativa) **Alchemy** ou **QuickNode**: RPC e webhooks das redes EVM
  - [ ] **Helius**: dados da Solana
  - [ ] **Supabase**: banco de dados e atualização ao vivo no site
  - [ ] (opcional) **Etherscan API v2**: histórico de transações das redes EVM

---

## 3. Tarefas (eu faço quando o servidor existir)

### Fase A: colocar o projeto no ar
- [x] Subir a v0.5.2 para o repositório (as 50 wallets da BNB foram removidas depois)
- [x] Adicionar `CLAUDE.md` (este arquivo), `.vercelignore`, `data/` e `scripts/`
- [x] Confirmar o deploy na Vercel (framework "Other", sem build, diretório raiz `/`)

### Fase B: backend e banco de dados
- [ ] Criar as tabelas no Supabase: `wallets`, `tokens`, `holdings`, `trades`, `cabals`, `cabal_members`, `scan_candidates`, `rotation_log`
- [ ] Endpoint de webhook na Vercel (`/api/webhook`) que recebe as transações do provedor, interpreta compra/venda e grava no banco
- [ ] Atualização ao vivo: o site recebe as mudanças do Supabase sem recarregar a página
- [ ] Trocar os dados fixos do `index.html` (listas `ee`, `te`, `ne`) por leitura da API/banco

### Fase C: redes (foco em EVM)
- [ ] **Base**
- [ ] **Ethereum**: o RPC público falhou, precisa de provedor pago
- [ ] **Elysium** (FOCO): L2 da Kinetiq ligada à Hyperliquid, chain ID **99901**, mainnet desde 09/11/2026, gás em HYPE. RPC oficial `https://rpc.elysium.kinetiq.xyz`; explorador `https://elysium.kinetiq.xyz/explorer` (atrás da proteção anti-robô da Vercel). IDs: GeckoTerminal `elysium`, DexScreener `elysium`. Tokens nascem em launchpads (Montra, Ascend, Eleos) com pools estilo Uniswap v4. **Não confundir** com a Elysium antiga da Vulcan Forged (chain ID 1338/1339).
  - Os RPCs da Elysium recusaram conexões vindas do ambiente do Claude (403). Pelo navegador ou pelo servidor devem funcionar. Provedores com RPC: QuickNode, Dwellir, Chainstack; dados de trades: Bitquery.
- [ ] **Robinhood Chain**: chain ID **4663**. RPC `https://robinhood-rpc.publicnode.com`; explorador Blockscout `https://robinhoodchain.blockscout.com`. IDs: GeckoTerminal `robinhood`, DexScreener `robinhood`.
- [ ] **Solana**: endereços próprios, via Helius
- Lembrete: nas redes EVM o mesmo endereço vale em todas, então uma wallet é vigiada em todas as redes de uma vez.

### Fase D: scan de wallet real
- [ ] Trocar o scan **simulado** da Mandy (cole um endereço → score) pelo cálculo real com as regras da seção 4
- [ ] Trocar também o scan simulado de **token** (CA)
- [ ] Wallet escaneada com score alto entra na fila de candidatas (seção 5)

### Fase E: rotação diária da lista principal (seção 5)
- [ ] Tarefa agendada (Vercel Cron) todo dia às **00:00 de Brasília** (03:00 UTC)
- [ ] Registrar cada troca em `rotation_log` e mostrar em **Recent Network Signals**
- [ ] Trocar "Last sync" por "Next rotation" (contagem regressiva)

### Fase F: página de cabalas
- [ ] Nova página listando os grupos de cabala detectados, com a **wallet principal** em destaque
- [ ] Cada grupo mostra o tipo, o token, o tamanho, o padrão, os totais e a lista de membros
- [ ] O detector de cabalas roda de novo a cada atualização de dados

### Fase G: tokens (fazer quando o servidor estiver ligado; pedido do dono em 01/12/2026)
- [ ] Os tokens do site vêm **das wallets do Top 50**: o que elas estão **segurando agora** (saldo atual), **sem poeira** (posição abaixo de US$ 20 não conta).
- [ ] Em cada token: **quantas das 50 wallets estão ligadas nele**.
- [ ] Em cada wallet: **quantos tokens estão ligados nela** (só posições acima de US$ 20).
- [ ] Ordenar os tokens por **assimetria** (seção 4), formando um **Top 100**.
- Até lá, o site mostra os tokens que aparecem nos trades das 50 wallets (do snapshot), sem esforço extra nessa parte.
- [ ] Você manda o **CA** no chat → eu adiciono o token
- [ ] O score do token é calculado pelas wallets que estão segurando ele (seção 4)

### Fase D2: Mandy com links (feito em 01/12/2026)
- [x] Embaixo de cada resposta da Mandy há botões: token/wallet do site → abre a visão de bolhas; token fora do site → DexScreener (rede descoberta pela API); wallet fora do site → DeBank e Basescan. Código: `scripts/mandy_links.py` (o `build_site.py` aplica sozinho).
- [ ] Quando o scan for real, o texto do scan simulado ("scanned on Base") deve dizer a rede verdadeira.

### Fase D3: galáxia e relevância (feito em 01/12/2026)
- [x] Cada wallet mostra os **12 tokens mais relevantes**; "SHOW MORE" abre um 2º anel com até **30**; "SHOW LESS" volta. Token aberto: 16 wallets → até 60.
- [x] Relevância: **seguro hoje** = 10 + 2·log10(valor) + qualidade (liquidez/volume) + consenso (quantas das 50 wallets estão no token); **negociado** = qualidade + consenso + recência. Tokens mortos (sem volume e sem liquidez) saem.
- [x] Sem ruído: poeira (< US$20), stablecoins, KNTQ/MONTRA/WHYPE como ponte, clones de símbolo e clones por homóglifo (ex.: "Pеrp" com "е" cirílico). HYPE/WHYPE/KNTQ entram quando a posição passa de US$ 1.000.
- [x] Zoom/arrastar no gráfico (+ − ⟲, Ctrl+roda/pinça do trackpad, pinça no celular), contador "12 / 30 TOKENS" e link **"FULL PORTFOLIO · DEBANK ↗"** (o DeBank suporta a Elysium, id `elysium`; Robinhood = `hood`). Visão de tokens mostra só o Top 100.
- [x] **Navegação com zoom (02/12/2026, pedido do dono: "ao aproximar, as wallets saem do quadro"):**
  - Causa: o SVG do gráfico tem `overflow: visible`, então com zoom as bolhas eram desenhadas por cima da página toda.
  - Agora, com zoom, o gráfico fica recortado no quadro, com bordas esfumadas.
  - Navegar: arrastar, roda do mouse ou dois dedos no trackpad, setas do teclado (com o gráfico em foco), setas na tela (◀ ▲ ▼ ▶ e ⟲) e **minimapa** no canto (clicar ou arrastar).
  - Zoom: botões + − ⟲ (suaves), Ctrl/⌘ + roda ou pinça no ponto do mouse, duplo clique ou duplo toque (no máximo, volta ao início), pinça no celular, teclas + − 0. Nível visível (ex.: "2.6×"), até 5×.
  - Sem zoom, a roda rola a página normalmente e aparece uma dica de como dar zoom (no máximo 4 vezes).
  - A partir de ~1.8×, cada wallet ganha um rótulo extra com os 2 tokens principais e quantos mais tem (ex.: "$CLU · $ORL +28").
  - Cuidado: já existe uma função `nxHint` (dicas da Mandy); a da galáxia se chama `nxGHint`. As teclas que o gráfico usa param a propagação (senão o atalho de setas do menu rouba o foco).
- [ ] **Referral do DeBank:** não foi encontrado programa público que pague por indicação de links de perfil. Se o dono conseguir um código/link de indicação na conta dele, acrescentar ao link em `scripts/galaxy.py` e `scripts/mandy_links.py`.
- Código: `scripts/galaxy.py` (aplicado pelo `build_site.py`).

### Fase D4: voz e presença da Mandy (feito em 01/12/2026)
- [x] Celular: áudio e voz destravados no toque que abre o terminal e no envio (exigência do iOS); botão de microfone sempre visível (sem reconhecimento de fala no navegador → abre o teclado para ditar; microfone bloqueado → avisa).
- [x] Sem falas repetidas: 12 saudações (com hora do dia), 6 "bem-vindo de volta" e dicas de tela variadas, sem repetir as últimas (guardado no navegador); pose aleatória.
- [x] Voz do navegador mais natural (tom 1.03 em vez de 1.22) e leitura de valores ("$319K" → "319 thousand dollars", "x3.7" → "3.7 times").
- [x] **Voz nas respostas com dados SEM API (03/12/2026, pedido do dono: "a API da fala é muito cara"):** quando a resposta não tem
  gravação (nomes de tokens, carteiras, scores), ela fala uma frase curta gravada ("Aqui está essa carteira. O score e as
  posições estão na tela.") e os dados ficam escritos. Frases em `NXF` (`mandy_voice.py`): carteira, token e geral. O site
  **não chama mais** `/api/tts` (o arquivo segue no repositório, desligado).
- Frases gravadas: `assets/vo/en/*.bt1.mp3` e `assets/vo/pt/*.js2.mp3` (chave = hash FNV do texto), 175 por idioma. Código: `scripts/mandy_voice.py` (aplicado pelo `build_site.py`).

### Fase D5: rádio (feito em 01/12/2026; menu e favoritas em 03/12/2026)
- [x] Widget "‹ RADIO · ESTAÇÃO ›" na barra de cima (no celular vira uma faixa abaixo do menu). Estações geradas ao vivo pelo navegador, sem arquivos e sem direitos autorais. Código: `scripts/radio.py`.
- [x] **19 estações** (17 + ORCHESTRAL e NY, ver abaixo): NEXORA FM (a original), LO-FI BEATS, SYNTHWAVE, DEEP AMBIENT, BOOM BAP, CHILLHOP, JAZZ LOUNGE, DEEP HOUSE,
  TECHNO, DRUM & BASS, TRAP, CITY POP, DOWNTEMPO, RETRO 8-BIT, SPACE DRIFT, **METAL** e **AKU AKU BEAT** (pedidos do dono).
  - **Favoritas de fábrica:** as 5 originais + DEEP HOUSE, TECHNO, METAL, AKU AKU BEAT, ORCHESTRAL e NY (`nx_rfv=4`).
  - **METAL (03/12/2026):** substitui o antigo NU METAL, que o dono achou ruim e mandou **remover por completo** (estação, motor
    `numetal.py`, estúdio `studio.py` e `data/numetal_song.json` foram apagados; quem tinha NU METAL nas favoritas passa a ter METAL,
    no mesmo lugar da lista, índice 15). Composição **original** no clima do metal dos games dos anos 90 (16 bits): 150 BPM, Mi menor,
    32 compassos: intro com galope abafado (1–4), riff principal com pedal em Mi (5–12, bumbo duplo a partir do 9), refrão Em–C–D–B
    com guitarra solo e segunda voz em terças (13–20), arpejos de chip (21–24), solo com escala menor harmônica (25–30), quebra e
    virada de tons (31–32). Guitarras com distorção de verdade (`mtDist`: WaveShaper, uma de cada lado do estéreo), baixo serra.
    Não copia nenhuma música de jogo.
  - **AKU AKU BEAT:** música **original** no clima das fases tribais/ilha do Crash Bandicoot Warped (marimba, bongôs, chocalho,
    baixo funkeado, metais curtos, assobio na melodia). Não copia a melodia do jogo (direitos autorais). O nome usa um personagem
    da franquia; se um dia for problema, trocar o nome (ex.: "TIKI BEAT").
  - Volumes medidos e equilibrados (RMS ~0,02–0,05).
- [x] **Setinhas ‹ › = só as favoritas** (sem nenhuma favorita, passam por todas). Tocar no **nome da estação** abre o menu com
  todas: tocar uma estação, ★ favoritar / ☆ desfavoritar, BPM de cada uma, equalizador animado na que está tocando.
  Favoritas e estação atual ficam guardadas no navegador (`nx_rfav` pelos nomes, `nx_radio`). Fecha com ✕, ESC ou clique fora.
- **ORCHESTRAL** (PT: ORQUESTRAL) e **NY** (03/12/2026, pedidos do dono): estações compostas do zero, originais.
  - ORCHESTRAL: 84 BPM, Ré menor, 16 compassos (cordas em ostinato, contrabaixo, coro, trompas, tímpanos, taikô, melodia de violinos
    a partir do compasso 9, dobrada uma oitava abaixo no 13).
  - NY: rap de Nova York no clima dos jogos de luta de rap dos anos 2000 (90 BPM, swing 1,16): piano sombrio dissonante, baixo grave,
    bateria boom bap pesada, orquestra hit e scratch a cada 4 compassos. Não copia nenhuma música.
  - As duas entram nas favoritas de fábrica (quem já tinha favoritas ganha as duas uma vez).
- Nova estação = item em `NXR.st.push(...)` (`n` nome, `e` segundos por semicolcheia = 60/BPM/4, `sw` swing, `f(passo, tempo)`
  usando `nxTone`/`nxNoise`/`nxChord`/`NXD`). A Fase J (tela estilo Def Jam) pode partir desse menu.

### Fase J: página de músicas estilo Def Jam (FUTURO, pedido do dono)
- [ ] Uma página/tela de **configurações de música** inspirada no menu de músicas do Def Jam (PS2): lista de faixas/estações, a faixa tocando agora em destaque, botões para pular, escolher e ligar/desligar faixas da rotação.
- [ ] Mostrar "tocando agora" com nome da faixa ao trocar de música (como no jogo).
- [ ] Possível ampliar com faixas reais (só com licença: royalty-free/CC0 ou músicas próprias), além das estações geradas.

### Fase K: otimização de desempenho (feita em 01/12/2026)
Medido com Playwright + CDP (celular simulado, CPU 4x mais lenta + rede 4G; scripts de medição não ficam no repositório).
- Diagnóstico: rede já era leve (~0,2 MB, vozes sob demanda). O gargalo era a CPU com a página parada (64% no celular), quase todo trabalho de desenho do navegador; o maior culpado era o canvas de poeira de tela cheia (#dust), seguido do gráfico SVG (5.945 elementos) e de 4 loops de animação pedindo quadros 60×/s.
- [x] `vercel.json`: `/assets/*` com `Cache-Control: public, max-age=31536000, immutable` (nomes têm hash; antes era max-age=0 e tudo era revalidado a cada visita). O `index.html` continua sem cache longo (atualizações aparecem na hora).
- [x] `scripts/perf.py`: poeira mais leve no celular (6 manchas/50 partículas), ligações wallet↔token criadas sob demanda (−2.220 elementos SVG), `content-visibility:auto` nas seções abaixo do gráfico, e no celular todas as animações agrupadas e limitadas a ~30 qps (computador segue a 60).
- Resultado (celular simulado): CPU parada 3.178 → ~1.800 ms a cada 5 s (−43%); travadas no carregamento 3.092 → ~900 ms; elementos na página 7.397 → 5.177. Computador: travadas no carregamento 553 → ~80 ms.
- Testado e descartado: pré-renderizar o cenário de fundo (SVG com desfoques) não muda o carregamento de forma mensurável.
- Verificado no ar: 2ª visita carrega todos os arquivos do cache sem consultar o servidor; com o limite de 30 qps o conteúdo aparece no mesmo tempo (834 ms vs 873 ms sem limite). O LCP alto que aparece em testes automáticos (~9 s) é efeito de cliques simulados; para visitante real o LCP é o logo, ~0,9 s.
- Ideias futuras: `prefers-reduced-data`/modo econômico de bateria desligando a poeira; carregar os tokens além do Top 100 só ao abrir uma wallet.
- Referências: web.dev (canvas performance, content-visibility), MDN (Optimizing canvas), docs da Vercel (cache-control headers).

### Fase L: polimento visual (feito em 02/12/2026; PODE SER DESFEITO, ver abaixo)
Pedido do dono: deixar o site mais polido (cores, formas, sombras, a Mandy com mais sombra), **sem mudar a estrutura nem a identidade** e sem pesar. O terminal da Mandy ficou como estava.
- **Checkpoint de antes do polimento:** branch `checkpoint-antes-design-2026-12-02` = commit `38a4ff5`.
- **Para desfazer (se o dono pedir "volta pro checkpoint"):** fazer um commit de reversão do polimento no `main` (`git revert` do commit "Polimento visual…") ou restaurar os arquivos do checkpoint (`git checkout 38a4ff5 -- index.html scripts/build_site.py` + apagar `scripts/polish.py`) e dar push. Não usar force-push no `main`.
- Código: `scripts/polish.py` (CSS estático, aplicado por último pelo `build_site.py`). O que mudou:
  - sombras em camadas tingidas de azul-marinho, com luz vinda de cima, nos painéis, botões, TVs laterais e no painel da Mandy;
  - filete de luz no topo de cada painel; bordas um pouco mais suaves;
  - tabelas com números alinhados, hover com barra azul à esquerda;
  - pílula "Strongest signal" sem estourar a lateral;
  - Mandy no computador: sombra de contato nos pés, poça de luz azul no chão e sombra projetada. A luz de recorte original (fria à esquerda, quente à direita) foi mantida;
  - barra de rolagem, seleção de texto e foco do teclado no tom do site.
- **Cuidados (aprendidos):**
  - No modo normal (FX · HIGH) os painéis são **vidro translúcido com desfoque** e deixam passar a luz azul do cenário; não deixar o fundo opaco. Só no modo `lite` eles são opacos (regras `.lite …` próprias).
  - Nos testes automáticos o site cai sozinho para `lite` (FPS baixo). Para avaliar o visual, forçar HIGH clicando em `#fxb`.
- Medido: desempenho igual ao de antes (CPU parada e travadas dentro do ruído, computador e celular); +5 KB de CSS.
- Referências: Josh W. Comeau, "Designing Beautiful Shadows in CSS"; Tobias Ahlin, "Smoother & sharper shadows with layered box-shadows"; estética FUI/HUD (bordas finas luminosas, brilho só no que importa).

### Fase M: Mandy em vídeo (preparado em 02/12/2026; esperando os vídeos do dono)
Pedido do dono: a Mandy vai virar animações curtas em loop (~6 s). O site já está pronto; **enquanto não houver vídeos, nada muda no site**.
- **Como o dono manda:** um vídeo por pose, com o nome da pose (`idle.mp4`, `wave.mp4`…).
  - A única obrigatória é `idle` (parada). As outras podem chegar aos poucos: pose sem vídeo continua com a imagem parada.
- **Poses** (os nomes são os do código):
  - Figura principal: `wave` (aceno), `present` (apresentando), `count` (contando), `point` (apontando), `arms_crossed` (braços cruzados), `finger_up` (dedo para cima), `invite` (convidando), `idle` (parada).
  - O terminal usa também: `thinking`, `listening`, `explaining`, `point_left`, `present_left`, `excited`, `thumbs_up`, `shrug`, `caution`, `thanks`.
- **Formato pedido:** corpo inteiro, câmera parada, 5–8 s, 24–30 qps, fundo **verde liso** ou transparente (ProRes 4444, WebM com alfa ou pasta de PNGs).
  - Não usar fundo azul: o moletom é azul.
  - O mais fácil é animar as imagens do kit: `python3 scripts/mandy_loops.py --kit PASTA` gera as 8 poses atuais em fundo verde, 1080×1920.
  - Figura com mais de ~1300 px de altura deixa o busto do terminal nítido.
- **Converter e publicar:**
  1. `python3 scripts/mandy_loops.py PASTA_DOS_VIDEOS` → grava `assets/mandy/` e `data/mandy_loops.json`.
  2. `python3 scripts/build_site.py scripts/base_index.html index.html`.
  3. Conferir, fazer o commit e dar push.
  - Para tirar uma pose: `--remove nome`. Para ver o que está no site: `--list`.
- **O que o conversor faz:**
  - tira o verde e o reflexo verde;
  - encaixa no molde das imagens atuais (cabeça em y=5, pés em y=1083, centro dos pés por pose), então as poses ficam alinhadas e as sombras no lugar;
  - emenda o fim no começo (0,5 s), para o loop não pular;
  - gera três recortes: corpo 732×1100, busto do terminal 1152×804 e rosto do celular 240×308;
  - grava em AV1 e H.264 no formato "alfa empilhado" (cor em cima, transparência embaixo).
  - Tamanho nos testes: corpo ~170–230 KB (AV1) / ~340–460 KB (H.264) por pose; rosto ~50 KB.
- **No site** (`scripts/mandy_video.py`, aplicado pelo `build_site.py` só se houver loops):
  - desenha num canvas WebGL; a luz de recorte e a cor ficam no shader, e o brilho e as sombras são CSS fixo (sem filtro por quadro);
  - usa AV1 quando o aparelho decodifica bem, senão H.264 (Safari/iPhone);
  - carrega só com a Mandy ligada e pausa quando não está à vista (a figura pausa com o terminal aberto);
  - no computador, baixa as outras poses da figura em segundo plano.
  - Fica a imagem parada com: "reduzir movimento", economia de dados, sem WebGL, **WebGL por software (sem GPU)** ou autoplay bloqueado (modo de pouca energia do iPhone).
- **Testes:**
  - O Chromium dos testes não tem GPU (SwiftShader), então o vídeo se desliga sozinho. Para testar, abrir com `?mvforce`.
  - Esse Chromium não toca H.264, só AV1.
  - O `python3 -m http.server` não atende Range; use um servidor com Range, como a Vercel.
- **Medido** (teste com loops sintéticos, que não foram publicados):
  - decodificar o AV1 custa ~+135 ms a cada 5 s no computador;
  - o resto do custo no teste é a GPU emulada; em GPU real é cópia de textura;
  - desenhar no tamanho da tela cortou ~80% do desenho.
- **Referências:**
  - Jake Archibald, "Video with alpha transparency on the web" (2024): alfa empilhado e WebGL.
  - Rotato, "How to use transparent videos on the web" (ago/2026): Safari ainda sem WebM com alfa.
- [ ] Receber os vídeos, converter, conferir no navegador e publicar. **Em andamento (03/12/2026):** o dono manda um
  vídeo por vez (nome tipo `1_em_repouso.mp4`; o nome da pose vem do texto). Prontos: `idle`, `listening`, `wave`, `point`.
  Os vídeos chegaram em 720×1280 (busto do terminal um pouco suave); 1080×1920 é o ideal.
  - Achado: na figura principal a pose `idle` só era usada com a Mandy desligada (ligada, ela sorteia 0,1,2,3,5,6),
    então o loop `idle` nunca aparecia. Agora, depois de cada fala, ela volta ao `idle` (`mandy_video.py`, `Se.it`).
    No terminal: `idle` (7) quando parado, `listening` (9) ao digitar, `thinking` (8) ao enviar.
- **Contorno (03/12/2026):** a linha clara de 1 px em volta da Mandy vinha da luz de recorte do shader, desenhada *fora*
  da silhueta. Agora a luz fica *dentro* do corpo (mais fraca) e a borda do alfa é suavizada (média com os vizinhos e leve
  encolhimento). O conversor também encolhe o alfa 1 px e esfuma (`refine_edge`) nos próximos vídeos.
- [ ] (Se vierem com fundo comum, não verde) acrescentar remoção de fundo por IA ao conversor (ex.: RobustVideoMatting).

### Fase N: idiomas (feito em 03/12/2026, pedido do dono)
- [x] Seletor de idioma no topo (globo, entre RÁDIO e MÚSICA): English / Português. Troca **sem recarregar**: transição
  estilo HUD (~1 s, "LOADING LANGUAGE · PORTUGUÊS") e a Mandy confirma no idioma novo. Escolha lembrada no navegador;
  na 1ª visita segue o idioma do navegador. Música, Mandy e o que estiver aberto continuam como estavam.
- Código: `scripts/i18n_site.py` (aplicado por último pelo `build_site.py`) + textos em `scripts/i18n/pt.py`:
  `SAY` = falas fixas da Mandy (chave em inglês → português), `UI` = textos da tela (`@title:`/`@placeholder:`/`@aria-label:`
  para atributos), `RE` = moldes de frases com números (regex de frase inteira). O build grava `assets/i18n/pt.<hash>.json`,
  baixado só por quem escolhe português. Frase longa sem tradução exata é traduzida frase por frase.
- A tela é traduzida no lugar (guardando o original para voltar ao inglês); um MutationObserver traduz o que o site
  desenhar depois e **só fica ligado fora do inglês** (quem usa inglês não paga nada de desempenho).
- **Vozes:** inglês = **Brittney** (ElevenLabs `kPzsL2i3teMYv0FxEYQ6`, tag `bt1`), português = **Jessica** (`cgSgspJ2msm6clMCkdW9`,
  tag `js2`), gravada primeiro pela **Raquel** (`GDzHdQOi6jjf8zaXhCYD`, brasileira nativa) e convertida para o timbre da Jessica
  (speech-to-speech), modelo `eleven_multilingual_v2`. Se o dono achar que ainda soa estrangeira, voltar para a Raquel pura.
  - **Regra do dono: nunca português de Portugal.** A Jessica pura (americana) às vezes soava lusitana; por isso a conversão a partir da Raquel. Outras brasileiras testadas: Roberta `RGymW84CSmfVugnA5tvA`, Amanda Kelly
    `oi8rgjIfLgJRsQ6rbZh3`, Keren `33B4UnXyTNbgLmdEDh5P`, Marianne `iScHbNW8K33gNo3lGgbo`. Gravar/atualizar: `python3 scripts/mandy_tts.py en|pt`
  (grava só o que falta; `--dry` mostra o custo) → `assets/vo/<idioma>/<hash>.<voz>.mp3` + `data/voice_lines.json`.
  Trocar de voz = trocar a `tag` em `VOICES` (o nome do arquivo muda e o cache imutável não toca a voz velha).
  - **(DESLIGADO em 03/12/2026, custo alto; ver Fase D4)** Respostas com dados (pedido do dono: "quero ouvir ela falando muito"): `api/tts.js` gera a voz na hora com as mesmas
    vozes (modelo `eleven_flash_v2_5`, metade dos créditos; `ELEVEN_TTS_MODEL` troca) e a CDN da Vercel guarda cada frase por
    1 ano. **Precisa de `ELEVENLABS_API_KEY` nas variáveis da Vercel** (+ novo deploy); sem ela responde 503 e fica só o texto.
    Texto longo é dividido em frases (≤ 300 caracteres), baixadas em paralelo e tocadas em sequência (antes a fala cortava
    em 480 caracteres e as respostas com dados ficavam mudas: era o "às vezes ela para de falar"). Números lidos em
    português pelo `nxSayPT` ("$319K" → "319 mil dólares", "x3.7" → "3,7 vezes").
  - Conta ElevenLabs no plano **Creator** (~126 mil caracteres/mês, clonagem liberada). Para gravar, a chave fica nos segredos do
    ambiente do Claude (cabeçalho `xi-api-key`); para a voz ao vivo, também na Vercel (`ELEVENLABS_API_KEY`). Gravar as 83 falas dos dois idiomas custa ~13 mil caracteres.
- Como acrescentar um idioma: criar `scripts/i18n/<código>.py` no mesmo formato, pôr em `LANGS` (`i18n_site.py`) e em
  `VOICES` (`mandy_tts.py`), gravar as vozes e rodar o build.
- **Banco de falas (03/12/2026, pedido do dono: "ela sempre responde algo sem gastar API"):** `scripts/mandy_chat.py`
  - `BANK` (≈35 temas: o que é a NEXORA, como funciona, grátis, quem criou, atualização/rotação, redes, Hyperliquid/HYPE,
    launchpads, FDV, liquidez, risco, PnL, airdrop, robôs, golpe/honeypot, links DexScreener/DeBank, bolhas, scan, rádio,
    idioma, carteira inteligente, sinal, "não entendi", "e agora?", e conversa: idade, cor, solteira, triste, piadas…);
  - `EXACT` (frase inteira: não, ok, kkkk), `YES` ("sim/quero" abre a melhor carteira, que é o que as falas oferecem);
  - `DATA_JS`: perguntas com dados que o motor original não sabia: top N carteiras/tokens, melhor operação, token com mais
    carteiras, entrada mais cedo, risco e liquidez de um token, "repete".
  - Correções no motor: tokens achados pelo **nome** (antes só pelo id `t3`, então "me fala do AGARTHA" nunca funcionava;
    nomes que são palavras comuns, como SCORE/EARLY/HOLD, só valem com `$`), carteiras 1 a 50 (antes 1 a 10), "maior
    posição" = a de maior fatia (sem posição aberta → diz isso).
  - Nova resposta = item em `BANK` + tradução em `SAY` + `python3 scripts/mandy_tts.py en` e `pt`.
- **Respostas padrão (03/12/2026, pedido do dono: "até ter o Haiku, respostas padrão para saber como está a voz"):**
  `scripts/mandy_chat.py` responde sozinho a conversa casual: tudo bem?, teste de voz / fala alguma coisa (3 falas em
  rodízio), piada (3), você é real?, de onde você é, que rede é essa, o que é cabala, te amo, legal/show, canta, token
  favorito. Todas estão no `SAY` e gravadas nas duas vozes (inglês Brittney `bt1`, português Jessica `js2`), então tocam a
  voz de verdade sem chave nenhuma na Vercel. Nova resposta = item em `GROUPS` + tradução em `SAY` + `mandy_tts.py en|pt`.
- **Voz PT atual: Jessica** (`cgSgspJ2msm6clMCkdW9`, tag `js2`): gravada primeiro com a Raquel e convertida para o timbre da
  Jessica (speech-to-speech), assim o sotaque é brasileiro. O manifesto `data/voice_lines.json` guarda os arquivos em
  `[idioma]['files']`.
- **Cérebro da Mandy (`api/mandy.js`, Claude Haiku):** só recebe o que o motor local não entendeu. Precisa de
  `ANTHROPIC_API_KEY` na Vercel; sem ela, tudo continua local.
- Tradução das respostas com dados: moldes `RE` + `WORDS` (BULLISH → EM ALTA, HIGH → ALTO…, aplicadas depois dos moldes;
  `$TOKEN` nunca é traduzido). Frase com "Rótulo: frase" traduz também o pedaço depois dos dois pontos.
- Ficam em inglês: a fala que o usuário digita, endereços, símbolos de tokens e as linhas de "log" do terminal.

### Fase O: fundo do site escolhido no editor (04/12/2026, pedido do dono)
Pedido: novas opções de fundo, só amostras, com um jeito intuitivo de editar. A intro e o fundo do terminal da Mandy **não mudam**.
- **Editor de fundos:** artifact "Fundos NEXORA" no chat (código em `scripts/bg_studio.html`). 8 cenas (PALCO, SALÃO, CIDADE,
  OBSERVATÓRIO, AURORA…), cada uma com cores, luz, neblina, estrelas, luz na Mandy, velocidade, vinheta, granulado e opções
  próprias, com a interface real do site por cima (captura) para ver como fica. "Copiar código" gera um texto `NXBG1:` + JSON em base64.
- **Como aplicar um código que o dono colar:** decodificar o base64 para `data/site_bg.json`, rodar o build, conferir e publicar
  primeiro no link de teste (`mandy-video`); `main` só com autorização.
- **Escolhido: PALCO** (holofote em cima da Mandy, anéis no chão, horizonte e grade em perspectiva). Config em `data/site_bg.json`.
- Código: `scripts/bgstage.py` (aplicado por último pelo `build_site.py`). Sem `data/site_bg.json`, volta o salão antigo.
  - Desenha na hora no tamanho real da tela: `#P1` = céu/chão/grade (mexe com o mouse como o cenário antigo; `#P2`/`#P3` ficam
    vazios só porque o código de paralaxe procura os três); `#nxstg` = holofote, anéis, luz e sombra presos aos pés da Mandy
    (medidos na tela; escala = altura da Mandy / 353). Redesenha ao redimensionar e quando a Mandy liga/desliga (ela muda de tamanho).
  - Sem o canvas de poeira (`#dust`) e sem o `#grade`; vinheta e granulado com os valores do editor; a poça de luz e a sombra
    do `polish.py` dão lugar às da cena. 2 animações só de transform/opacity, paradas no modo lite e com "reduzir movimento".
  - Celular (≤ 860 px): só céu, chão e grade (a Mandy não aparece no celular).
  - Medido (computador, 1440×900, FX HIGH): processador com a página parada ~365 → ~235 ms a cada 5 s (cerca de 35% a menos).
- Só PALCO foi levado ao site. Se o dono escolher outra cena, portar o desenho dela de `scripts/bg_studio.html` (objeto `S`)
  para o `bgstage.py` (hoje ele recusa no build qualquer cena que não seja PALCO).
- [ ] Publicar no `main` (aguardando autorização do dono).

### Fase P: animação ao trocar de idioma — PORTAL (04/12/2026, pedido do dono)
Pedido: "ao alterar um idioma, crie uma animação mais legal, algo com a animação 1 da Mandy (repouso)". Foram feitos 5 protótipos
(Holograma, Varredura, Portal, Cartão, Palco) num artifact no chat; código do protótipo em `scripts/lang_proto.html` (as imagens
e vídeos que ele usa ficaram só no artifact). O dono escolheu **Portal, velocidade 1×** (código `NXLG1:` = {"a":"portal","spd":1}).
- Como funciona (~3,1 s): o globo sai do botão de idioma (`#nxlang`), abre no meio da tela com a Mandy dentro (vídeo de repouso
  do busto, mesmo shader do `mandy_video.py`), o nome do idioma se decodifica, gira num clarão, o site troca de idioma e o globo
  volta para o botão. A Mandy confirma falando no idioma novo (se a voz estiver ligada). Sons: swoosh, chime, swoosh (efeitos do site).
- O idioma só troca depois que o pacote do idioma chegou; se demorar, o globo espera no meio (desiste em 9 s e o site fica como estava).
- Sem vídeo (GPU por software, modo lite, sem codec, sem WebGL): a Mandy aparece como imagem parada (`assets/mt/b07.*.webp`).
- "Reduzir movimento" no sistema: continua a transição antiga (HUD "Loading language" do `i18n_site.py`).
- Clique na tela depois da troca encerra a animação na hora. O vídeo começa a carregar quando o menu de idiomas abre.
- Código: `scripts/lang_portal.py` (aplicado logo depois do `i18n_site.py`); ele também expõe `M`, `GL` e `LOOK` no `window.nxMV`.
- [ ] Publicar no `main` (aguardando autorização do dono).

### Fase Q: indicação no BasedBot e no Altcoinist (04/12/2026, pedido do dono)
Pedido: ganhar a **comissão de indicação** (sem cobrar taxa própria). Cada botão abre o bot do Telegram **já no token** e
**sempre com o código de indicação do dono**:
- quem ainda não tem conta se cadastra com o código do dono;
- quem já tem conta com outro código cai direto no token, e a indicação não conta.
- **Vídeos promocionais** (prontos, em inglês, voz Brittney, música original): `NEXORA_x_basedbot.mp4` e `NEXORA_x_altcoinist.mp4`, 1920×1080, ~36 s.
  - Mostram: site → token → TRADE → "Trade on BasedBot/Altcoinist" → bot no token → compra em um toque → Mandy com NEXORA × logo do bot.
  - A tela do bot é uma simulação estilizada (marcada "ILLUSTRATIVE SIMULATION").
  - Código e como gerar de novo: `scripts/promo/` (README lá dentro). Os MP4 não ficam no repositório.
- [ ] **Botão TRADE no site** (só no link de teste primeiro): ao lado do DEXSCREENER na visão do token, um menu com:
  - "Trade on BasedBot" e "Trade on Altcoinist" (estilo da lista de bots do DexScreener; mesmo visual do vídeo);
  - nas wallets: abre o bot com o código e copia o endereço;
  - verificação no build: nenhum link sai sem o código.
  - **Falta o dono mandar:** o link "Shill" do BasedBot (formato `telegram.me/based_eth_bot?start=r_<código>_b_<token>`) e um link de token do Altcoinist (`@altcoinist_trenchbot`) com o código dele.
- Dados: BasedBot paga ~25% das taxas dos indicados (uma fonte fala em até 40%) e suporta HyperEVM. **Suporte à Elysium não confirmado** nos dois bots: testar com um CA da Elysium antes de publicar.

### Fase R: bolhas de vidro no gráfico (07/12/2026, pedido do dono; só no link de teste)
Escolhidas no **NEXORA Bubble Lab** (laboratório isolado, fora do repo): preset **"Escolhido"** = C · Quiet Orbit com movimento
"sutil" (efeito no anel externo ao clicar em SHOW MORE). Ajuste do dono depois da escolha: **toda bolha de carteira mostra nome e
SCORE dentro**, sempre visíveis.
- Código: `scripts/bubble_skin.py` (aplicado por último pelo `build_site.py`). O preset fica no próprio arquivo (`PRESET`, mesmo
  formato do JSON exportado pelo laboratório) e o ajuste em `AJUSTES`.
- Troca só a aparência do `#g`: bolhas de vidro (carteira com nome/score, token com ícone), anéis-guia que seguem os raios do
  layout, linhas finas sem tracejado animado, TRADED tracejado, relação da wallet selecionada em âmbar, bolhas 3% menores.
  **Não mexe** em layout, câmera, zoom, SHOW MORE, limites, dados, score, tooltip, cliques, âncoras nem links.
- **Desfazer:** apagar as 2 linhas `import bubble_skin` / `s=bubble_skin.apply(s)` do `build_site.py` e rodar o build.
- `main` só com autorização do dono.

### Fase S: faixa do token e item ROADMAP (07/12/2026, pedido do dono; só no link de teste)
Pedido: link do X, página do token na Pons e o CA para copiar "na interface principal de maneira discreta e futuramente mais
detalhado no roadmap". O dono aprovou a simulação ("pode ser assim mesmo").
- Faixa fina logo abaixo de "AI WALLET INTELLIGENCE", no computador e no celular: `CA 0x12…ab8f ⧉ · 𝕏 · PONS ↗`.
  - Clicar no CA copia o endereço completo e mostra "COPIED"/"COPIADO" por 1,6 s (com aviso para leitor de tela). Sem https,
    copia pelo caminho alternativo (textarea + execCommand).
  - X e Pons abrem em nova aba (`noopener noreferrer`).
- O 1º item "..." bloqueado do menu virou **"03  ROADMAP"** com o selo "SOON"/"EM BREVE"; clicar só pisca o selo. A seção
  detalhada (CA completo, rede, Pons, X, etapas) é a próxima fase.
- Código: `scripts/token_bar.py` (aplicado pelo `build_site.py` depois do `bubble_skin.py`). Dados em `TOKEN`, no próprio arquivo:
  `ca`, `x`, `pons`, `ticker`. Campo vazio = item escondido; com os três vazios, a faixa não aparece (o ROADMAP aparece sempre).
  - O build para se o CA não tiver formato de endereço (0x + 40 hex, ou base58), se um link não for https ou se o link do X
    não for do x.com/twitter.com.
- Testado numa cópia com dados fictícios: 10 tamanhos de tela (1920×1080 até 320×568), inglês e português, cópia real para a
  área de transferência, setas do teclado; 0 erros e 0 requisições externas.
- [x] **X da NEXORA: @nexora_Pons** (https://x.com/nexora_Pons, enviado pelo dono em 07/12/2026). Já está na faixa, que por
  enquanto mostra só o botão do X. Serve também para as legendas dos vídeos.
- [ ] **Falta o dono mandar:** link da página do token na Pons, CA e ticker. Depois: preencher `TOKEN`, rodar o build,
  conferir e publicar no link de teste.
- [ ] Quando o token estiver no ar, atualizar a resposta da Mandy "NEXORA is coming soon on Pons" para apontar a faixa.
- **Desfazer:** apagar as 2 linhas `import token_bar` / `s=token_bar.apply(s)` do `build_site.py` e rodar o build.
- `main` só com autorização do dono.

### Fase H: tirar o que ainda é demonstração
- [ ] Gráfico **Accumulation Timeline** (barras aleatórias) → acumulação real por dia
- [ ] Linhas pequenas de histórico (aleatórias) → histórico real
- [ ] Números decorativos das laterais (28.436 wallets, 4.928 nodes…) → números reais ou retirar
- [ ] Voz da Mandy: as falas gravadas são dos dados antigos, então gravar falas novas ou usar voz gerada na hora
- [ ] Campos que hoje viraram "Best trade" e "Transactions" podem voltar a ser **Win rate** e **Wallet age** quando houver histórico completo

### Fase I: melhorar os dados
- [ ] Analisar mais tokens e mais redes para achar wallets que acertam em **vários** tokens (hoje cada wallet tem só 1 token)
- [ ] Ativar a detecção de **cabala entre tokens** (wallets que entram juntas em lançamentos diferentes)
- [ ] PnL pelo preço exato de cada transação, e não pelo preço por hora
- [ ] Verificar golpes: honeypot, liquidez falsa, clones (muitos "vencedores" da Base eram golpe)

---

## 4. Regras de negócio

### Pontos da wallet
- Base: **% de PnL**. Valem mais **lucros grandes em tokens recém-lançados**.
- **Quanto mais barato o token na entrada, maior o potencial**, então entrada com FDV baixo ganha bônus.
- **Peso relativo:** o tamanho da posição conta, e US$ 50 vale menos que US$ 50 mil.
- **Mínimo de US$ 20.** Ignorar airdrop e poeira.
- **Quanto mais cedo a entrada, melhor.** Mas se várias wallets boas seguram um token há muito tempo, isso também é sinal.
- Excluir robôs (mais de 100 trades num token ou mais de 30 mil transações) e contratos.
- Fórmula atual: `log2(múltiplo) × tamanho da posição × (0,5 + bônus de entrada cedo) × bônus de token barato`, multiplicada por um bônus quando a wallet acerta em vários tokens.

### Score do token
- Soma ponderada dos pontos das wallets que **estão segurando** o token. Wallets com mais pontos pesam mais.
- A quantidade de wallets sozinha não define o ranking.

### Cabalas
- **Nunca aparecem na lista principal.** Vão para a página de cabalas.
- Tipos detectados:
  - **Mesmo padrão:** 4 ou mais wallets com as mesmas compras e vendas e valor parecido no mesmo token.
  - **Impressão digital:** número de transações quase igual e entrada no mesmo período. Inclui duplas e trios que entram no mesmo minuto com o mesmo valor.
  - **Sniper de lançamento:** carteiras novas (menos de 50 transações) comprando nos primeiros 6 minutos.
  - **Fazenda de carteiras novas:** carteiras com até 20 transações fazendo compras do mesmo tamanho na mesma hora.
  - **Entre tokens:** 3 ou mais wallets que entram juntas (até 120 s de diferença) em 2 ou mais tokens.
- Cada grupo tem uma **wallet principal**: a de mais pontos.

### Assimetria do token (proposta, aguardando confirmação do dono)
- Quanto maior a assimetria, melhor para comprar. **Assimetria = Convicção × Espaço para subir × Saída segura × Momento**
- **Convicção:** soma do score das wallets que seguram o token, pesada pela fatia da carteira de cada uma nele.
- **Espaço para subir:** quanto menor o FDV, maior a nota (US$ 100 mil = 3; 1 milhão = 2; 10 milhões = 1; acima de 100 milhões = 0).
- **Saída segura:** liquidez pequena demais para o tamanho do token derruba a nota. Possível honeypot é excluído.
- **Momento:** wallets boas entrando nas últimas horas somam pontos; várias boas segurando há muito tempo também contam.
- Fora do ranking: stablecoins, ETH/WETH, BTC, SOL e outras grandes (sem assimetria), além de airdrops e poeira abaixo de US$ 20.

### Página inicial
- Exatamente **50 wallets**, todas sem cabala.
- Hoje há um limite de 12 wallets por token, para a lista não ficar concentrada num token só.

---

## 5. Rotação diária (regra que você definiu)

- O site **precisa estar sempre mudando**, mas durante **24 horas** a lista fica igual.
- Quando alguém **escaneia uma wallet** e ela tem **score alto**, ela vira **candidata**.
- Na virada do dia (**00:00 de Brasília**), as melhores candidatas **substituem as wallets mais fracas** da lista. Exemplo: sai a nº 49 e entra a escaneada.
- Condições para a candidata entrar:
  - score real maior que o da wallet que ela substitui;
  - passar nos filtros: não ser cabala, nem robô, nem contrato, e ter compras de pelo menos US$ 20.
- Também entram na rotação as wallets da **reserva**: boas, sem cabala, mas que ficaram fora só pelo limite por token. Assim a lista muda mesmo nos dias sem scans.
- Toda troca fica registrada e aparece nos sinais do site: "0xABCD… entrou no Top 50 no lugar de 0x1234… (score 64 → 79)".

### Decisões que faltam (me responda quando for implementar)
- [ ] Quantas trocas no máximo por dia? (sugestão: até 5)
- [ ] O que é "score alto" para virar candidata? (sugestão: maior que o da nº 40 da lista)
- [ ] Quais posições podem ser trocadas? (sugestão: as 10 últimas, nº 41 a 50)
- [ ] Manter o limite por token na rotação? (sugestão: limite flexível de 15 por token)
- [ ] Uma wallet que saiu pode voltar? Depois de quantos dias?

---

## 6. Como fazer atualizações

- Toda mudança vira um **commit** no repositório, e a Vercel publica sozinha.
- Para mudanças, me mande o pedido no chat ou um zip novo. Eu sincronizo os arquivos (apagando os que saíram da pasta `assets/`, porque os nomes têm código de versão), faço o commit e dou push.
- Tokens novos: mande o **CA** no chat.

---

## 7. Estrutura do repositório

```
index.html, assets/, og.jpg, LEIA-ME.txt   → o site (servido pela Vercel)
api/tts.js                                → voz neural da Mandy (função da Vercel; precisa de chave)
vercel.json                               → cabeçalhos de cache (assets imutáveis por 1 ano)
data/                                     → listas geradas pela análise (não públicas; vazia no momento)
scripts/pipeline/                         → análise on-chain usada para achar as wallets
scripts/build_site.py                     → injeta data/nexora_wallets.json no index.html (rótulo da rede: NEXORA_CHAIN_LABEL; relógio = hora do snapshot, `generated_at` do holdings, ou NEXORA_NOW)
scripts/polish.py, perf.py, galaxy.py…    → ajustes aplicados pelo build_site.py (polimento visual, desempenho, galáxia, Mandy, rádio)
scripts/bgstage.py, bg_studio.html        → fundo do site (cena escolhida, data/site_bg.json) e o editor de fundos (Fase O)
scripts/lang_portal.py, lang_proto.html   → animação Portal ao trocar de idioma e o protótipo das 5 opções (Fase P)
scripts/promo/                            → vídeos promocionais NEXORA × BasedBot / Altcoinist (Fase Q)
scripts/bubble_skin.py, token_bar.py      → bolhas de vidro do gráfico (Fase R) e faixa do token com CA/X/Pons + item ROADMAP (Fase S)
scripts/base_index.html                   → index.html original da v0.5.2 (base de todo build: build_site.py base_index.html index.html)
scripts/mandy_loops.py, mandy_video.py    → Mandy em vídeo: conversor dos loops e tocador do site (Fase M)
CLAUDE.md                                 → este arquivo
```

### Como a análise foi feita (`scripts/pipeline/`, rodar dentro dessa pasta)
1. `winners.py`: busca no GeckoTerminal os tokens recentes (até 75 dias) que subiram muito → `winners.json`
2. `fetch.py`: acha a primeira transferência real de cada token e baixa 3 dias de transferências via RPC público (limite de 50 mil blocos por consulta) → `raw/`
3. `analyze2.py`: compradores iniciais, PnL estimado (preço por hora do GeckoTerminal), descarta tokens manipulados → `res2.json`
4. `split.py`: pontos, detecção de cabalas, 50 sem cabala, reserva → `data/`
5. `python3 scripts/build_site.py scripts/base_index.html index.html`: monta o site a partir do `index.html` original da v0.5.2 (guardado em `scripts/base_index.html`)

### Método atual (sem chave de provedor): trades públicos do GeckoTerminal
1. `trades_scan.py [redes] [idade máx em dias] [pools por rede]`: lista pools de tokens recentes e baixa os **últimos 300 trades** de cada pool (≥ US$ 20), com a wallet que assinou a transação → `trades_raw.json`, `trades_ledger.json`. Use `GK_SPACING=6.5` para não levar bloqueio (limite do GeckoTerminal).
2. `score_trades.py`: pontos, robôs/agregadores, cabalas (mesmo padrão, entrada sincronizada, entre tokens), 50 sem cabala com a **Elysium preenchendo primeiro** (`NEXORA_FOCUS`), reserva → `data/` (`nexora_wallets.json` com as posições de cada wallet, `nexora_tokens.json`, `nexora_cabals.json`, `nexora_reserve.json`)
3. `holdings_scan.py`: tokens de cada wallet direto da blockchain da Elysium. Lê todas as transferências das 50 wallets desde o início da rede (o RPC oficial aceita consulta por wallet em blocos de 1 milhão), confirma o saldo no contrato e pega preço/liquidez no DexScreener → `data/nexora_holdings.json` (`wallets` = saldo atual ≥ US$20; `traded` = tokens reais negociados recentemente). O RPC tem limite de ritmo: lotes pequenos com nova tentativa. Tokens de launchpad não informam liquidez: valem se tiverem volume.
4. `python3 scripts/build_site.py scripts/base_index.html index.html`: injeta os dados no site. Cada wallet mostra até 12 tokens: **forte** = segura hoje (≥ US$20), **fraca** = negociou recentemente. Ficam fora stablecoins, KNTQ/MONTRA como ponte e clones de símbolo.
- Limite dos trades: só os mais recentes de cada pool (~1 hora nos mais negociados). Rodando de forma contínua no servidor, o histórico se acumula.
- O RPC da Elysium bloqueia a identificação padrão do Python (urllib): use um User-Agent próprio (`nexora-research/0.1`).

Limitações conhecidas: RPC público lento e com limite; nós públicos não permitem consultar todas as transferências de uma wallet (só por token); a Ethereum devolveu logs vazios no nó gratuito; datas do GeckoTerminal às vezes vêm erradas (por isso o `fetch.py` procura o início real na blockchain). No servidor, trocar por Alchemy/QuickNode.
