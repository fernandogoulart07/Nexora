"""Manifesto do caso (dados congelados): confere o recibo na Base (RPC público) e grava manifest.json.
Uso: python3 manifest.py  (sem rede, usa o recibo salvo em receipt.json)"""
import json, os, datetime, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
H = '0x4d120a4fa967fde2e0eed9bc131657300f1f6197a7da99b17e56c9e982144723'
RPC = 'https://mainnet.base.org'
TR = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'


def rpc(m, p):
    req = urllib.request.Request(RPC, data=json.dumps(dict(jsonrpc='2.0', id=1, method=m, params=p)).encode(),
                                 headers={'Content-Type': 'application/json', 'User-Agent': 'nexora-research/0.1'})
    return json.load(urllib.request.urlopen(req, timeout=30))['result']


rp = os.path.join(D, 'receipt.json')
if not os.path.exists(rp):
    r = rpc('eth_getTransactionReceipt', [H]); b = rpc('eth_getBlockByNumber', [r['blockNumber'], False])
    json.dump(dict(receipt=r, block_timestamp=int(b['timestamp'], 16)), open(rp, 'w'), indent=1)
R = json.load(open(rp)); r = R['receipt']
WALLET = '0x0f0067cd819cb8f20bda62046daff7a2b5c88280'; ROUTER = '0x0b0b18effe597714da672faf5c5f8736532c0a7e'
POOL = '0x21594b992f68495dd28d605834b58889d0a727c7'; VIRT = '0x0b3e328455c4059eeb9e3f84b5543f74e24e7e1b'
WETH = '0x4200000000000000000000000000000000000006'
tr = [dict(token=lg['address'], frm='0x' + lg['topics'][1][26:], to='0x' + lg['topics'][2][26:], raw=str(int(lg['data'], 16)))
      for lg in r['logs'] if lg['topics'][0] == TR]


def dec18(raw):
    s = raw.rjust(19, '0'); i, f = s[:-18], s[-18:].rstrip('0')
    return f'{int(i)}.{f}' if f else str(int(i))


for x in tr:
    x['sym'] = 'WETH' if x['token'] == WETH else 'VIRTUAL' if x['token'] == VIRT else '?'
    x['amount'] = dec18(x['raw'])
ts = datetime.datetime.fromtimestamp(R['block_timestamp'], datetime.timezone.utc)
short = lambda a: a[:6] + '…' + a[-4:]
M = dict(network='Base Mainnet', chain_id=8453, block=int(r['blockNumber'], 16), utc=ts.strftime('%Y-%m-%d %H:%M:%S'),
         hash=H, hash_short=H[:8] + '…' + H[-6:], status='SUCCESS' if r['status'] == '0x1' else 'FAILED',
         wallet=WALLET, wallet_short='0x0F00…8280', router=ROUTER, router_short='0x0b0b…0a7e', pool=POOL, pool_short='0x2159…27c7',
         virtual_ca='0x0b3e328455c4059EEb9e3f84b5543F74E24e7E1b', dex='AERODROME', pair='VIRTUAL / WETH',
         transfers=tr, basescan='https://basescan.org/tx/' + H)
chk = [
    ('status sucesso', r['status'] == '0x1'),
    ('bloco 67,669,145', M['block'] == 67669145),
    ('horário 2026-12-08 10:03:24 UTC', M['utc'] == '2026-12-08 10:03:24'),
    ('remetente = wallet', r['from'] == WALLET), ('chamada ao router', r['to'] == ROUTER),
    ('WETH wallet → pool 0.024908', any(x['sym'] == 'WETH' and x['frm'] == WALLET and x['to'] == POOL and x['amount'] == '0.024908' for x in tr)),
    ('VIRTUAL pool → wallet 132.909005250568767026', any(x['sym'] == 'VIRTUAL' and x['frm'] == POOL and x['to'] == WALLET and x['amount'] == '132.909005250568767026' for x in tr)),
    ('3º movimento WETH pool → outro 0.00024908', any(x['sym'] == 'WETH' and x['frm'] == POOL and x['to'] != WALLET and x['amount'] == '0.00024908' for x in tr)),
    ('mesmo endereço na saída e na entrada', {x['frm'] for x in tr if x['sym'] == 'WETH' and x['to'] == POOL} == {x['to'] for x in tr if x['sym'] == 'VIRTUAL'}),
    ('CA do VIRTUAL', M['virtual_ca'].lower() == VIRT),
]
M['checks'] = [dict(name=n, ok=bool(o)) for n, o in chk]
json.dump(M, open(os.path.join(D, 'manifest.json'), 'w'), indent=1)
for n, o in chk: print('OK ' if o else 'FALHA', n)
assert all(o for _, o in chk)
