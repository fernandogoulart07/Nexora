import json,sys,os,gzip
from concurrent.futures import ThreadPoolExecutor
from rpc import *
from early import block_at
from gk import get
def find_start(net,tok,ts,pool=None):
    if pool:
        h=get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{pool}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=base&before_timestamp={ts+40*86400}")
        c=sorted(h['data']['attributes']['ohlcv_list']) if h else []
        if c: ts=c[0][0]+12*3600
    b=block_at(net,ts-86400); end=bn(net)
    step=50000
    while b<end:
        L=logs(net,tok,b,min(end,b+step-1))
        if L: return int(L[0]['blockNumber'],16)
        b+=step
    return None
def fetch(w,days=3):
    net,tok=w['net'],w['token']
    f=f"raw/{net}_{tok}.json.gz"
    if os.path.exists(f): return f
    sb=find_start(net,tok,w['first_ts'],w['pool'])
    if sb is None: return None
    st=int(block(net,sb)['timestamp'],16)
    eb=block_at(net,st+days*86400)
    chunks=[(s,min(eb,s+49999)) for s in range(sb,eb+1,50000)]
    with ThreadPoolExecutor(4) as ex: parts=list(ex.map(lambda c:logs(net,tok,c[0],c[1]),chunks))
    # chunk boundary timestamps for piecewise interpolation
    with ThreadPoolExecutor(4) as ex: tss=list(ex.map(lambda c:int(block(net,c[0])['timestamp'],16),chunks))
    ev=[]
    for p in parts:
        for x in p:
            if len(x['topics'])<3: continue
            ev.append([int(x['blockNumber'],16),'0x'+x['topics'][1][-40:],'0x'+x['topics'][2][-40:],x['data'],x['transactionHash']])
    json.dump(dict(start_block=sb,start_ts=st,end_block=eb,anchors=[[c[0],t] for c,t in zip(chunks,tss)]+[[eb,st+days*86400]],ev=ev),gzip.open(f,'wt'))
    return f
if __name__=='__main__':
    S=json.load(open('sel.json'))
    for w in S:
        try: print(w['net'],w['name'][:20],fetch(w),flush=True)
        except Exception as e: print('ERR',w['name'],str(e)[:150],flush=True)
