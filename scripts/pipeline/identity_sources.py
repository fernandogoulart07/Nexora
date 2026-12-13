#!/usr/bin/env python3
"""Pistas de identidade (leads) a partir de APIs externas. SÓ NO SERVIDOR, nunca no site.

Regra (WALLET_LABELS_FOMO.md, METHODOLOGY_V3): etiqueta de terceiros é PISTA, não prova. Este script só grava
`data/identity_leads.json`; nada aqui cria etiqueta, muda o Nexora Score ou entra no site. Uma pista vira registro em
`data/wallet_identities.json` só depois de verificada (posse da carteira confirmada, métricas recalculadas on-chain pela
política V3, seguidores lidos da fonte oficial) e revisada.

Fontes e variáveis de ambiente (nenhuma chave vai para o frontend, para o repositório ou para a saída):
  okx      OKX Onchain OS, ranking de carteiras (KOL / smart money / baleia) por rede: só DESCOBERTA.
           OKX_API_KEY, OKX_SECRET_KEY, OKX_API_PASSPHRASE
  debank   DeBank Cloud, saldo das carteiras acompanhadas (indício para BALEIA; a política pede confirmação on-chain).
           DEBANK_ACCESS_KEY
  x        X API v2, seguidores públicos de um @ (indício para INFLUENCER; a ligação @ ↔ carteira é verificada à parte).
           X_BEARER_TOKEN
  fomoapi  fomoapi.io (serviço INDEPENDENTE, não é do FOMO): perfil público de um @ do FOMO. PnL "informado pelo FOMO"
           nunca vira ROI. FOMOAPI_KEY, FOMOAPI_BASE_URL e FOMOAPI_AUTH_HEADER (o nome do cabeçalho não é público:
           conferir no painel da conta antes de usar).

Uso:
  python3 scripts/pipeline/identity_sources.py --dry                   # mostra o que faria e quais chaves faltam
  python3 scripts/pipeline/identity_sources.py --sources okx --chain base
  python3 scripts/pipeline/identity_sources.py --sources debank,x,fomoapi
"""
import argparse, base64, datetime, hashlib, hmac, json, os, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.environ.get('NEXORA_DATA') or os.path.join(ROOT, 'data')
UA = 'nexora-research/0.1'
ENV = {
    'okx': ['OKX_API_KEY', 'OKX_SECRET_KEY', 'OKX_API_PASSPHRASE'],
    'debank': ['DEBANK_ACCESS_KEY'],
    'x': ['X_BEARER_TOKEN'],
    'fomoapi': ['FOMOAPI_KEY', 'FOMOAPI_BASE_URL', 'FOMOAPI_AUTH_HEADER'],
}
# ids de rede de cada provedor. None = não confirmado: o adaptador pula a rede em vez de adivinhar.
OKX_CHAIN = {'base': '8453', 'robinhood': None, 'elysium': None}
DEBANK_CHAIN = {'base': 'base', 'robinhood': 'hood', 'elysium': 'elysium'}
OKX_WALLET_TYPE = {'1': 'KOL', '3': 'SMART_MONEY', '4': 'WHALE'}   # docs: walletType 1=KOL, 3=Smart Money, 4=Whale


def now_ms():
    return int(time.time() * 1000)


def missing(src):
    return [k for k in ENV[src] if not os.environ.get(k)]


def get_json(url, headers, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json', **headers})
    for k in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and k < 2:
                time.sleep(2 + 3 * k)
                continue
            raise RuntimeError(f'HTTP {e.code} em {urllib.parse.urlsplit(url).netloc}{urllib.parse.urlsplit(url).path}') from None
        except urllib.error.URLError as e:
            if k < 2:
                time.sleep(2)
                continue
            raise RuntimeError(f'rede: {e.reason}') from None


# ---- OKX: GET /api/v6/dex/market/leaderboard/list (assinatura HMAC-SHA256 de timestamp+método+caminho+corpo)
def okx_leads(chain, dry):
    ci = OKX_CHAIN.get(chain)
    if not ci:
        return [], f'okx: rede {chain} sem chainIndex confirmado na documentação: pulada'
    out = []
    for wt, kind in OKX_WALLET_TYPE.items():
        q = urllib.parse.urlencode({'chainIndex': ci, 'timeFrame': '3', 'sortBy': '1', 'walletType': wt})
        path = '/api/v6/dex/market/leaderboard/list?' + q
        if dry:
            print('  okx GET', path)
            continue
        t = datetime.datetime.now(datetime.timezone.utc)
        ts = t.strftime('%Y-%m-%dT%H:%M:%S.') + f'{t.microsecond // 1000:03d}Z'
        sig = base64.b64encode(hmac.new(os.environ['OKX_SECRET_KEY'].encode(), (ts + 'GET' + path).encode(), hashlib.sha256).digest()).decode()
        j = get_json('https://web3.okx.com' + path, {'OK-ACCESS-KEY': os.environ['OKX_API_KEY'], 'OK-ACCESS-SIGN': sig,
                                                      'OK-ACCESS-TIMESTAMP': ts, 'OK-ACCESS-PASSPHRASE': os.environ['OKX_API_PASSPHRASE']})
        if str(j.get('code', '0')) != '0':
            return out, f'okx: resposta {j.get("code")} {str(j.get("msg", ""))[:80]}'
        for r in j.get('data') or []:
            a = str(r.get('walletAddress') or '').lower()
            if len(a) != 42 or not a.startswith('0x'):
                continue
            out.append({'source': 'okx_leaderboard', 'chain': chain, 'address': a, 'hint': kind,
                        'third_party': {k: r.get(k) for k in ('realizedPnlUsd', 'realizedPnlPercent', 'winRatePercent', 'lastActiveTimestamp')},
                        'observed_at_ms': now_ms(), 'note': 'third-party label: lead only; recompute on-chain (V3) before any label'})
        time.sleep(1.2)
    return out, None


# ---- DeBank Cloud: saldo das carteiras acompanhadas (posições com preço), por rede
def debank_leads(chain, wallets, dry):
    cid = DEBANK_CHAIN.get(chain)
    out = []
    for a in wallets:
        url = 'https://pro-openapi.debank.com/v1/user/token_list?' + urllib.parse.urlencode({'id': a, 'chain_id': cid, 'is_all': 'false'})
        if dry:
            print('  debank GET', url.split('?')[0], '·', a[:10] + '…')
            continue
        j = get_json(url, {'AccessKey': os.environ['DEBANK_ACCESS_KEY']})
        usd = sum(float(t.get('amount') or 0) * float(t.get('price') or 0) for t in j if isinstance(t, dict) and t.get('price'))
        out.append({'source': 'debank_token_list', 'chain': chain, 'address': a, 'hint': 'PORTFOLIO',
                    'third_party': {'priced_usd': round(usd, 2), 'tokens': len(j)}, 'observed_at_ms': now_ms(),
                    'note': 'portfolio estimate from a third party: confirm balances on-chain before WHALE'})
        time.sleep(0.4)
    return out, None


# ---- X API v2: seguidores públicos de um @ (o @ precisa estar ligado à carteira por outra prova)
def x_leads(handles, dry):
    out = []
    for h in handles:
        url = f'https://api.x.com/2/users/by/username/{urllib.parse.quote(h)}?user.fields=public_metrics,profile_image_url,verified'
        if dry:
            print('  x GET', url.split('?')[0])
            continue
        j = get_json(url, {'Authorization': 'Bearer ' + os.environ['X_BEARER_TOKEN']})
        d = j.get('data') or {}
        pm = d.get('public_metrics') or {}
        if not d:
            continue
        out.append({'source': 'x_api_v2', 'handle': h, 'hint': 'FOLLOWERS', 'observed_at_ms': now_ms(),
                    'third_party': {'followers': pm.get('followers_count'), 'x_id': d.get('id'), 'avatar': d.get('profile_image_url')},
                    'note': 'followers from the official API; wallet ownership still needs its own proof'})
        time.sleep(1.0)
    return out, None


# ---- fomoapi.io (independente): perfil público de um @ do FOMO
def fomoapi_leads(handles, dry):
    base = (os.environ.get('FOMOAPI_BASE_URL') or '').rstrip('/')
    out = []
    for h in handles:
        url = f'{base}/v2/users/{urllib.parse.quote(h)}'
        if dry:
            print('  fomoapi GET', '/v2/users/' + h)
            continue
        j = get_json(url, {os.environ['FOMOAPI_AUTH_HEADER']: os.environ['FOMOAPI_KEY']})
        out.append({'source': 'fomoapi_unofficial', 'handle': h, 'hint': 'FOMO_PROFILE', 'observed_at_ms': now_ms(),
                    'third_party': {k: j.get(k) for k in ('handle', 'username', 'wallets', 'addresses', 'followers', 'avatar') if k in j},
                    'note': 'unofficial API: FOMO-reported numbers are never ROI; profile URL must be confirmed on fomo.family'})
        time.sleep(0.5)
    return out, None


def main():
    ap = argparse.ArgumentParser(description='Pistas de identidade (só servidor). Nada aqui cria etiqueta.')
    ap.add_argument('--sources', default='okx,debank,x,fomoapi')
    ap.add_argument('--chain', default='base', choices=['robinhood', 'base', 'elysium'])
    ap.add_argument('--dry', action='store_true', help='não chama nada: mostra as chamadas e as chaves que faltam')
    ap.add_argument('--out', default=os.path.join(DATA, 'identity_leads.json'))
    a = ap.parse_args()
    srcs = [s.strip() for s in a.sources.split(',') if s.strip()]
    for s in srcs:
        if s not in ENV:
            sys.exit(f'fonte desconhecida: {s}')
    wallets = []
    try:
        wallets = [w['address'].lower() for w in json.load(open(os.path.join(DATA, 'nexora_wallets.json')))['wallets'] if w.get('address')]
    except Exception:
        pass
    handles = {'x': set(), 'fomo': set()}
    try:
        for r in json.load(open(os.path.join(DATA, 'wallet_identities.json'))).get('records', []):
            if r.get('fomo_handle'):
                handles['fomo'].add(str(r['fomo_handle']).lstrip('@'))
            for l in r.get('links') or []:
                if l.get('platform') == 'x' and l.get('url'):
                    p = urllib.parse.urlsplit(l['url']).path.strip('/').split('/')
                    p and p[0] and handles['x'].add(p[0])
    except Exception:
        pass
    leads, notes = [], []
    for s in srcs:
        miss = missing(s)
        if miss and not a.dry:
            notes.append(f'{s}: pulada, faltam {", ".join(miss)}')
            continue
        if a.dry:
            print(f'{s}: ' + (f'faltam {", ".join(miss)}' if miss else 'chaves presentes'))
        try:
            if s == 'okx':
                got, n = okx_leads(a.chain, a.dry)
            elif s == 'debank':
                got, n = debank_leads(a.chain, wallets, a.dry)
            elif s == 'x':
                got, n = x_leads(sorted(handles['x']), a.dry)
            else:
                got, n = fomoapi_leads(sorted(handles['fomo']), a.dry)
        except RuntimeError as e:
            got, n = [], f'{s}: {e}'
        leads += got
        n and notes.append(n)
    for n in notes:
        print(n)
    if a.dry:
        return
    doc = {'about': 'LEADS ONLY. Third-party labels and numbers are not proof and never become labels or scores directly. '
                    'See risk-intelligence/WALLET_LABELS_FOMO.md.',
           'generated_at_ms': now_ms(), 'chain': a.chain, 'notes': notes, 'leads': leads}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(doc, open(a.out, 'w'), indent=1)
    print(f'{len(leads)} pistas → {os.path.relpath(a.out, ROOT)}')


if __name__ == '__main__':
    main()
