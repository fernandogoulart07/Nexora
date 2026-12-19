"""Logo squares that link out: the launchpad where a token was launched and DEX Screener.

Pedido do dono (18/12/2026): "sempre que possível, coloque a logo do launchpad para a pessoa clicar e entrar no
lançamento... um quadrado com a logo do Dex Screener, um quadrado com a logo do launchpad". Sem nome escrito, só a logo,
e por enquanto sem código de indicação (o dono manda os códigos depois: trocar `token`/`site` aqui).

- Launchpad de cada token: scripts/radar/launchpads.py → data/nexora_launchpads.json (hook do pool V4 / factory do par).
- Link do token só quando o formato da página foi conferido (`token`); sem isso, a logo leva ao site do launchpad;
  sem site conferido, não aparece logo.
    Pons:  https://ponsfamily.com/launchpad/<CA>   (conferido em 18/12/2026: a página do NEXORA abre com o título dele)
    Bankr: https://bankr.bot/launches/<CA>         (página de detalhe do token na ajuda oficial da Bankr)
    Long:  só o app (app.long.xyz); a página do token não pôde ser conferida (proteção anti-robô)
- Logos (scripts/brand/): Pons e Bankr = favicon oficial; Long = logo do diretório madeonsol.com (o site deles bloqueia
  leitura automática); DEX Screener = favicon oficial. Gerar o WebP de novo (precisa do Pillow):
      python3 scripts/brand_links.py --logos      → assets/lp/<id>.<hash>.webp (64×64)
"""
import glob
import hashlib
import io
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

LAUNCHPADS = {
    'pons': {'n': 'Pons', 'token': 'https://ponsfamily.com/launchpad/{ca}', 'site': 'https://ponsfamily.com'},
    'bankr': {'n': 'Bankr', 'token': 'https://bankr.bot/launches/{ca}', 'site': 'https://bankr.bot'},
    'long': {'n': 'Long', 'token': None, 'site': 'https://app.long.xyz'},
}
DEX_URL = 'https://dexscreener.com/robinhood/{id}'
# logo id -> (source, fraction of the square the image fills)
LOGO_SRC = {
    'pons': ('scripts/brand/lp_pons.png', .9),
    'bankr': ('scripts/brand/lp_bankr.png', 1.0),
    'long': ('scripts/brand/lp_long.jpg', 1.0),
    'dex': ('scripts/brand/dexscreener.png', 1.0),
}


def make_logos():
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(ROOT, 'assets', 'lp'), exist_ok=True)
    S, N = 256, 64
    for k, (src, fr) in LOGO_SRC.items():
        im = Image.open(os.path.join(ROOT, src)).convert('RGBA')
        side = min(im.size)
        im = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2))
        c = Image.new('RGBA', (S, S), (0, 0, 0, 255))
        z = round(S * fr)
        c.alpha_composite(im.resize((z, z), Image.LANCZOS), ((S - z) // 2, (S - z) // 2))
        m = Image.new('L', (S, S), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, S - 1, S - 1), radius=S // 5, fill=255)
        c.putalpha(m)
        c = c.resize((N, N), Image.LANCZOS)
        b = io.BytesIO()
        c.save(b, 'WEBP', quality=90, method=6)
        h = hashlib.sha1(b.getvalue()).hexdigest()[:8]
        for old in glob.glob(os.path.join(ROOT, 'assets', 'lp', k + '.*.webp')):
            os.remove(old)
        out = os.path.join(ROOT, 'assets', 'lp', f'{k}.{h}.webp')
        open(out, 'wb').write(b.getvalue())
        print('brand_links: logo', os.path.relpath(out, ROOT), len(b.getvalue()), 'bytes')


def logo(k):
    f = glob.glob(os.path.join(ROOT, 'assets', 'lp', k + '.*.webp'))
    if len(f) != 1:
        raise SystemExit(f'brand_links: logo {k!r} não encontrada em assets/lp (rode: python3 scripts/brand_links.py --logos)')
    return 'assets/lp/' + os.path.basename(f[0])


def load_tokens():
    """token address -> launchpad id, only launchpads with a logo and a checked link."""
    f = os.path.join(ROOT, 'data', 'nexora_launchpads.json')
    if not os.path.exists(f):
        return {}
    doc = json.load(open(f))
    return {a: v['lp'] for a, v in doc.get('tokens', {}).items()
            if v.get('lp') in LAUNCHPADS and (LAUNCHPADS[v['lp']]['token'] or LAUNCHPADS[v['lp']]['site'])}


def js_config():
    """NXLP for the page: {lp: {n, u (token page with {ca}) or s (site), lg}, dex: {u, lg}}."""
    cfg = {k: {'n': v['n'], 'u': v['token'], 's': v['site'], 'lg': logo(k)} for k, v in LAUNCHPADS.items()}
    cfg['dex'] = {'n': 'DEX Screener', 'u': DEX_URL, 'lg': logo('dex')}
    return cfg


if __name__ == '__main__' and '--logos' in sys.argv:
    make_logos()
