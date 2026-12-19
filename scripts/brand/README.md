# Marcas de terceiros usadas pela NEXORA

`fomo_symbol.png`: símbolo oficial do FOMO (FOMO Labs Inc.), extraído do `favicon.svg` publicado em https://fomo.family/
(lido em 13/12/2026; quadrado escuro #0B091F com o símbolo lilás #EAEDFF). O build (`scripts/wallet_identity.py`) gera a
versão pequena em WebP para o site.

**Uso condicionado:** os termos do FOMO (https://fomo.family/terms, seções 8.3(e)(iii) e 13) pedem autorização prévia por
escrito para sites promocionais/de afiliado que usem o nome ou o logo do FOMO. A chave `identidade_wallets` só deve ser
ligada em produção depois dessa autorização (programa de afiliados: https://fomo.family/affiliates) e registrada em
`risk-intelligence/identity-config.json` (`fomo.brand_authorization_verified`). O kit oficial de marca está no link "Brand"
do rodapé do site do FOMO (pasta do Google Drive com "Logos", "Word mark" e "fomo Brand Kit.pdf"): conferir as regras de uso
antes de publicar e trocar este arquivo pelo logo do kit, se eles pedirem.

## Launchpads e DEX Screener (18/12/2026)

Quadrados clicáveis só com a logo (sem nome escrito), a pedido do dono: o launchpad onde o token nasceu e a DEX Screener.
Gerados em `assets/lp/<id>.<hash>.webp` (64×64) por `python3 scripts/brand_links.py --logos` (precisa do Pillow).

- `lp_pons.png`: favicon oficial da Pons (https://ponsfamily.com).
- `lp_bankr.png`: favicon oficial da Bankr (https://bankr.bot), convertido do `.ico`.
- `lp_long.jpg`: logo da Long (app.long.xyz) tirada do diretório madeonsol.com, porque o site da Long bloqueia leitura
  automática. Trocar pela logo oficial se o dono mandar.
- `dexscreener.png`: favicon oficial da DEX Screener (https://dexscreener.com).

Links sem código de indicação por enquanto; quando o dono mandar os códigos, trocar em `LAUNCHPADS` no `scripts/brand_links.py`.
