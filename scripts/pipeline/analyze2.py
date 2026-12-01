import json,gzip,os,bisect,collections,math
from concurrent.futures import ThreadPoolExecutor
from rpc import *
from gk import get
ZERO='0x0000000000000000000000000000000000000000';DEAD={ZERO,'0x000000000000000000000000000000000000dead'}
CC=json.load(open('code.json')) if os.path.exists('code.json') else {}
def isc(net,a):
    if a in DEAD: return True
    k=net+a
    if k not in CC:
        try:
            c=code(net,a);CC[k]=len(c)>2 and not c.startswith('0xef0100')
        except Exception: CC[k]=False
    return CC[k]
def ecall(net,to,data): return call(net,'eth_call',[{'to':to,'data':data},'latest'])
def run(w):
    net,tok=w['net'],w['token'];f=f"raw/{net}_{tok}.json.gz"
    if not os.path.exists(f): return None
    d=json.load(gzip.open(f,'rt'));ev=d['ev']
    if len(ev)<200: return dict(skip='poucas transferencias')
    A=d['anchors'];ab=[a[0] for a in A]
    def bts(b):
        i=max(0,min(len(A)-2,bisect.bisect_right(ab,b)-1));(b0,t0),(b1,t1)=A[i],A[i+1]
        return t0+(b-b0)*(t1-t0)/max(1,b1-b0)
    dec=int(ecall(net,tok,'0x313ce567'),16);sup=int(ecall(net,tok,'0x18160ddd'),16)/10**dec
    h=get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{w['pool']}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=base&before_timestamp={d['start_ts']+30*86400}")
    hp=sorted(h['data']['attributes']['ohlcv_list']) if h else []
    if not hp: return dict(skip='sem precos')
    hts=[c[0] for c in hp]
    def price(ts):
        i=bisect.bisect_right(hts,ts)-1
        return hp[0][1] if i<0 else hp[i][4]
    cnt=collections.Counter()
    for e in ev: cnt[e[1]]+=1;cnt[e[2]]+=1
    top=sorted(cnt,key=lambda a:-cnt[a])[:400]
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda a:isc(net,a),top))
    # sources = contracts among top addresses (pools, routers, curves)
    src={a for a in top if isc(net,a)}|DEAD
    W={}
    for b,fr,to,data,tx in ev:
        v=int(data,16)/10**dec if data not in ('0x','') else 0
        if v==0: continue
        ts=bts(b);p=price(ts)
        if fr in src and fr!=ZERO and to not in src:
            r=W.setdefault(to,dict(buy=0,sell=0,first=ts,ep=p,nb=0,ns=0,tok=0));r['buy']+=v*p;r['nb']+=1;r['tok']+=v
            if ts<r['first']: r['first'],r['ep']=ts,p
        elif to in src and fr not in src:
            if fr in W: W[fr]['sell']+=v*p;W[fr]['ns']+=1;W[fr]['tok']-=v
    buyers=[a for a,r in W.items() if r['buy']>=20]
    if len(buyers)<80: return dict(skip=f'so {len(buyers)} compradores >=$20')
    tot=sum(W[a]['nb'] for a in buyers);mx=max(W[a]['nb'] for a in buyers)
    if mx/tot>0.25: return dict(skip='wallet dominante (manipulado)')
    # check EOA status for buyers not yet checked (limit) and current balances
    cur=hp[-1][4] if w['cur'] is None else w['cur']
    buyers=sorted(buyers,key=lambda a:W[a]['first'])[:1500]
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda a:isc(net,a),buyers))
    buyers=[a for a in buyers if not CC.get(net+a)]
    def bal(a):
        try: return int(ecall(net,tok,'0x70a08231'+'0'*24+a[2:]),16)/10**dec
        except Exception: return 0
    with ThreadPoolExecutor(8) as ex: bals=dict(zip(buyers,ex.map(bal,buyers)))
    out=[]
    for a in buyers:
        r=W[a];held=bals[a]*cur
        out.append(dict(wallet=a,buy=r['buy'],sell=r['sell'],held=held,mult=(r['sell']+held)/r['buy'],entry_fdv=r['ep']*sup,
            hours=(r['first']-d['start_ts'])/3600,nb=r['nb'],ns=r['ns'],rank=0))
    out.sort(key=lambda x:x['hours'])
    for i,o in enumerate(out): o['rank']=i+1
    return dict(n_buyers=len(out),supply=sup,peak_fdv=max(c[2] for c in hp)*sup,start_ts=d['start_ts'],wallets=out)
if __name__=='__main__':
    S=json.load(open('sel.json'));R=json.load(open('res2.json')) if os.path.exists('res2.json') else {}
    for w in S:
        k=w['net']+':'+w['token']
        if k in R: continue
        try: r=run(w)
        except Exception as e: print('ERR',w['name'],str(e)[:150],flush=True);continue
        if r is None: continue
        r['name']=w['name'];r['net']=w['net'];R[k]=r
        json.dump(R,open('res2.json','w'));json.dump(CC,open('code.json','w'))
        print(w['net'],w['name'][:22],r.get('skip') or f"ok {r['n_buyers']} compradores, pico fdv ${r['peak_fdv']:,.0f}",flush=True)
