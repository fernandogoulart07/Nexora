# Três vídeos de 10 segundos (26/12/2026)

Pedido do dono: "um vídeo de 10 segundos anunciando o canal do telegram, um de 10 segundos direcionando a galera pro altcoinist e um direcionando pro fomo".
1920×1080, 60 qps, em inglês, sem voz. 120 por minuto: uma batida = 0,5 s.

| Arquivo | O que mostra | Música (rádio do site) |
|---|---|---|
| `NEXORA-Telegram-Channel-10s-en.mp4` | NEXORA IS ON TELEGRAM → every update, every new case, every new feature: you see it first → JOIN THE CHANNEL, `t.me/nexoraaipons` | DEEP HOUSE |
| `NEXORA-Altcoinist-10s-en.mp4` | Found a token on NEXORA? → TRADE ▾ → ALTCOINIST → "CA COPIED · PASTE IT IN THE BOT" → os 3 passos → trade from any token page | TECHNO |
| `NEXORA-FOMO-10s-en.mp4` | MANDY IS ON fomo → o cartão do perfil `@nexora_pons` → token signals, posted on FOMO → FOLLOW HER | SYNTHWAVE |

- **Links e nomes** vêm do próprio site (`data.py` lê `scripts/token_bar.py`, `trade.py` e `fomo.py` → `data.json`). Os links com código de indicação não aparecem na tela: o vídeo manda a pessoa para o site.
- **Logos:** Altcoinist e FOMO são os arquivos que o site usa (`scripts/promo/logo`, `scripts/brand`); o avião de papel é desenhado no código. O token do vídeo do Altcoinist é um exemplo sem nome (`$TOKEN`).
- **Som:** a estação do rádio do site a 120 por minuto e os efeitos do site no volume real (`../base-video/render_station.js` e `render_sfx.js`); −14 LUFS.
- **FOMO:** os termos deles pedem autorização por escrito para material promocional com o nome ou o logo ligado a indicação (ver "Marca do FOMO" no `CLAUDE.md`). O vídeo não mostra link de indicação.

```
export NXV_WORK=PASTA
python3 data.py
for v in tg alt fomo; do python3 mix.py $v; node rec.js preview $v 1.4,5.6,9.4; node rec.js part $v 0/1; node rec.js join $v; done
```
