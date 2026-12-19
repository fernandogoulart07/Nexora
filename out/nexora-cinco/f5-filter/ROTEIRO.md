# The Filter · 39 of 482 · roteiro

Filme cinematográfico da NEXORA, **16:9, 1920×1080, 30 qps, ~58 s, voz em inglês (Mandy, voz Brittney)**.
Método **misto**: cenas gráficas e telas do site montadas aqui + 4 tomadas do Grok (A, B, C e D; pacote em `grok/`).
Até as tomadas chegarem, cada janela do Grok tem uma cena substituta feita aqui (o filme já sai inteiro).

## Dados (rodada do radar de 19/12/2026, 00:45 UTC, Robinhood Chain)
Fonte: `data/nexora_token_radar.json` (`gateReasons` de cada token) e `data/nexora_token_gate.json`. Conferido por `assert` no `timeline.py`.

| Etapa (na ordem do filtro do site) | Sobram |
|---|---|
| Candidatos do radar | **482** |
| Mercado: valor ≥ US$ 5 mil, liquidez ≥ US$ 2 mil e ≥ 5% do valor, volume 24 h ≥ US$ 5 mil, compras na última hora, sem queda forte, sem robô de volume | **75** |
| Contrato (GoPlus): honeypot, taxas, travas do dono, pausa, lista negra, proxy, emissão | **52** |
| Vendedores reais: 8+ vendedores e 15+ carteiras diferentes em 24 h | **51** |
| Dev que nunca vendeu (nem 1 centavo; queimar ou travar não conta) | **39** |

- Motivos mais comuns: sem compras na última hora 325, volume de 6 h baixo 324, volume de 24 h baixo 301, valor abaixo de US$ 5 mil 193, liquidez abaixo do mínimo 52.
- Dos 75 que passaram no mercado, **20 tinham dev que vendeu**.
- **O que o filme não mostra:** a ordem do radar e qualquer peso ou nota (o método é segredo, Fase V). Os limites que aparecem são os da nota pública do radar no site.
- **Nenhum token é nomeado.** Os reprovados aparecem sem nome; os 39 aparecem como bolhas. Nada é sinal de compra (regra V3: todos em observação).

## Cenas

| # | Tempo | Imagem | Voz (inglês) |
|---|---|---|---|
| 1 | 0:00–0:06 | **Grok A**: mar escuro, centenas de bolhas de vidro subindo como lanternas. | "Every day, more than a hundred new tokens start trading on Robinhood Chain." (160 começaram a ser negociados nas 24 h antes da rodada) |
| 2 | 0:06–0:13 | Gráfico: o enxame com as 482 bolhas (uma por token; tamanho pelo valor). Contador **482**, "ONE SCAN · ROBINHOOD CHAIN · DEC 19, 2026". | "In one scan, our radar caught four hundred eighty-two. We ran every one through the same filter." |
| 3 | 0:13–0:22.5 | Gráfico: a linha do filtro varre o enxame; as reprovadas apagam e caem, com as etiquetas dos motivos (NO BUYS IN THE LAST HOUR 325…). **482 → 75**. | "Most were already dead. No buys in the last hour. No real volume. Nothing to sell into." |
| 4 | 0:22.5–0:28.5 | **Grok B**: uma bolha no pedestal, o laser revela o circuito dourado por dentro. | "Then we open the contract. Honeypots. Hidden taxes. Owner traps." |
| 5 | 0:28.5–0:34.5 | Gráfico: o painel FILTER com as 6 regras públicas (✓), a regra dos vendedores reais acende e "✕ 1 OUT". **52 → 51**. (A lista ✓/✕ do painel do site sai com defeito hoje; por isso foi redesenhada.) | "And real wallets must be able to sell. Not bots." |
| 6 | 0:34.5–0:45.5 | **Grok C** (a moeda escorrega da pilha, a luz fica vermelha) e depois o gráfico: a carteira do dev seguida pelas transferências, DEV WALLET → HOP 1 → HOP 2 → SWAP · POOL, "SOLD · ANY AMOUNT", "BURN · LOCK · STAKE = NOT A SALE"; corte seco, "out." no silêncio, as 12 caem e o carimbo **OUT · FOREVER**. **51 → 39** (dos 75: 20 dev vendeu, 9 robô de lançamento, 3 dev controla a liquidez). | "One rule never bends. If the developer sold, even one cent, the token is out. Forever." |
| 7 | 0:45.5–0:53 | **Grok D**: a Mandy apresenta as 39 bolhas douradas. (Substituta: a Mandy em vídeo do site, pose "present", na frente do mapa de bolhas desfocado; de 0:51 a 0:53 a tela do site flutuando.) | "Thirty-nine made it. Not a buy signal. Just the short list worth watching." |
| 8 | 0:53–0:58 | Assinatura: logo NEXORA, **39 / 482**, @nexora_Pons "ROBINHOOD CHAIN · SNAPSHOT 19 DEC 2026 · 00:45 UTC" e o aviso "Observation only. Not financial advice. Nothing here is approved or a buy signal." | (só música) |

## Som (`music.py`)
- Trilha **original**, composta aqui (88 BPM, Lá menor → Dó maior; sem copiar nenhuma música). Lá é o centro dos efeitos do
  site (rise e pulse em 55 Hz, metal em Lá; o swell é Dó com sétima maior = Lá menor com nona) e o chime em Dó maior marca a
  virada dourada. A grade começa para 43,6 s (dourado) cair numa batida; 13,55 s, o corte de 39,56 s e o logo também caem.
  - 0–6 pad + bordão + notas soltas (as bolhas subindo) · 6–13,5 pulso grave, bumbo leve depois de "We" · 13,5–22 tensão
    (Am9 · Fmaj7 · Dm9 · E7, filtro abrindo) · 22,5–28,5 inspeção: bordão, batida de coração e vidro · 28,5–34,5 pulso leve ·
    34,5–39,56 crescendo com rufo · **corte seco: "out." no silêncio, e o baque logo depois da palavra** · 43,6 Dó maior ·
    53,1 acorde final (Cmaj9) e fade.
- **Efeitos: só os do site, no volume real em relação à música** (regra de 12/12/2026), sem efeito sintetizado:
  `sfx/extract_sfx.py` copia o objeto de efeitos do `index.html` e `sfx/render_sfx.js` toca na mesma cadeia do site
  (master 0,85 → compressor). A trilha fica no nível da rádio do site (RMS ~0,022 nos trechos cheios).
  - hum (zumbido ambiente, 0–6 s) · rise (chega ao pico no corte para a cena 2) · swoosh nos cortes · err em cada motivo de
    reprovação · pulse quando cada etapa corta (fora das falas) · metal nos CHECK do contrato e na regra dos vendedores ·
    wallet (baque grave) no carimbo FOREVER · chime nos 39 · swell no logo.
  - Mudanças para não cobrir a voz: o swell saiu da abertura (ficava em cima de "hundred new tokens") e o pulse do "out."
    foi para depois da palavra; 'tick' e 'blip' do site são quase inaudíveis (picos 0,003) e não entraram.
  - Conferido por palavra (300–3.400 Hz): nenhuma palavra fica menos de 6 dB acima dos efeitos.
- A música abaixa sob a voz como no site (0,55 → 0,2, constante de 0,25 s).
- Mixagem: −15 LUFS, pico verdadeiro ≤ −1 dBTP.

## Como refazer
1. `python3 timeline.py` (dados, eventos, legendas e lista de efeitos → `tl.json` + SRT).
2. Voz (só se o texto mudar): `../common/vo.py`, `../common/vo_check.py`, `../common/vo_build.py`.
3. Efeitos: `python3 sfx/extract_sfx.py` e `NODE_PATH=$(npm root -g) node sfx/render_sfx.js hum rise swoosh err pulse metal wallet chime swell`.
4. `python3 music.py` → `audio/mix.wav`.
5. Quadros da Mandy (fora do git): `python3 mandy_frames.py bust present` → `../mandy/present/`.
6. Servidor `python3 -m http.server 8161` em `out/nexora-cinco/` e `../common/render_all.sh f5-filter` (a partir de `out/nexora-cinco/`).

## Voz
- ~95 palavras (~560 caracteres por tomada). Saldo da ElevenLabs em 19/12: 7,3 mil caracteres até 03/01/2027.
- Pronúncia conferida pela transcrição (Scribe) antes de montar.
