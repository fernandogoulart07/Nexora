import json,time,urllib.request,datetime
from gk import get
NOW=datetime.datetime(2026,12,1,tzinfo=datetime.timezone.utc).timestamp()
Q={'base':{'0x4200000000000000000000000000000000000006','0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'},
 'bsc':{'0xbb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c','0x55d398326f99059ff775485246999027b3197955','0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d','0x8d0d000ee44948fc98c9b98a4fa4921476f08b0d'},
 'eth':{'0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2','0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48','0xdac17f958d2ee523a2206206994597c13d6a9945'}}
pools={}
for net in ['base','bsc','eth']:
    urls=[f"https://api.geckoterminal.com/api/v2/networks/{net}/trending_pools?duration={d}&page={p}" for d in ['1h','6h','24h'] for p in range(1,6)]
    urls+=[f"https://api.geckoterminal.com/api/v2/networks/{net}/pools?sort=h24_volume_usd_desc&page={p}" for p in range(1,11)]
    for u in urls:
        d=get(u)
        if not d:continue
        for p in d.get('data',[]):
            a=p['attributes'];r=p['relationships']
            bt=r['base_token']['data']['id'].split('_',1)[1];qt=r['quote_token']['data']['id'].split('_',1)[1]
            if bt in Q[net] or qt not in Q[net]:continue
            liq=float(a.get('reserve_in_usd') or 0)
            k=(net,bt)
            if k not in pools or liq>pools[k]['liq']:
                pools[k]=dict(net=net,token=bt,pool=a['address'],name=a['name'],liq=liq,fdv=float(a.get('fdv_usd') or 0),dex=r['dex']['data']['id'])
    print(net,len(pools),flush=True)
json.dump([v for v in pools.values()],open('pools_all.json','w'))
print('ohlcv for',sum(1 for p in pools.values() if p['liq']>=20000),flush=True)
res=[]
for k,p in pools.items():
    if p['liq']<20000:continue
    d=get(f"https://api.geckoterminal.com/api/v2/networks/{p['net']}/pools/{p['pool']}/ohlcv/day?limit=1000&currency=usd&token=base")
    if not d:continue
    c=d['data']['attributes']['ohlcv_list']
    if not c:continue
    c.sort()
    first=c[0][0]
    if NOW-first>75*86400: continue
    o0=min(c[0][1],c[0][3]) if c[0][3]>0 else c[0][1]
    peak=max(x[2] for x in c); cur=c[-1][4]
    p.update(first_ts=first,open0=c[0][1],low0=c[0][3],peak=peak,cur=cur,mult_peak=peak/max(o0,1e-30),mult_cur=cur/max(o0,1e-30),days=len(c))
    res.append(p)
    if len(res)%10==0: print('progress',len(res),flush=True)
res.sort(key=lambda x:-x['mult_peak'])
json.dump(res,open('winners.json','w'),indent=1)
for p in res[:80]:
    print(p['net'],p['name'][:26].ljust(26),datetime.datetime.utcfromtimestamp(p['first_ts']).date(),f"x{p['mult_peak']:.1f} cur x{p['mult_cur']:.1f}",int(p['fdv']),int(p['liq']),p['dex'])
