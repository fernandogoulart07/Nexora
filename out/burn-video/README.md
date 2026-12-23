# Vídeo da queima de $NEXORA (22/12/2026)
26 s, 1920×1080, 60 qps, 120 BPM, em inglês e português, sem a Mandy e sem voz. Animação própria (nenhuma tela do site).

**Dados (`data.json`), lidos na blockchain em 23/12/2026:** o dev (`0xc7cc…20c5`) mandou 41.546.707,41 $NEXORA para `0x000…dEaD` às 23:23:12 UTC de
22/12, bloco 144.467.992: 4,1547% da oferta de 1 bilhão. Hash `0xa30cd860dd8746a37bfcba85e3e956badde5cbd7118edb3823c6a5c3accb6ccb`.
A carteira do dev recebeu 8 vezes, teve essa única saída (nunca vendeu) e ficou com 0. O `totalSupply()` do contrato continua 1 bilhão: os tokens
estão parados no endereço de queima, então dizer "4,15% da oferta queimada", não "a oferta diminuiu no contrato".

- `anim.html`, `anim.js`: tudo é função do tempo (`__frame(t)`). Um canvas 2D desenha a máscara (R = letra, G = combustível do fogo, B = brasa) e o shader
  faz fogo, letra virando brasa, brilho e reflexo no chão. O campo do fogo sai a meia resolução (8× mais rápido sem placa de vídeo).
- `score.py`: trilha original na estética de EIGHTEEN SECONDS e ruídos do fogo. Precisa de `fluidsynth`, `mido`, `scipy` e do
  MuseScore_General.sf3 como `$NXV_MODELS/m.sf3`.
- `NXV_MODELS=… NXV_WORK=… python3 score.py`; `node rec.js preview pt 6.5,10`; `node rec.js video pt`.
