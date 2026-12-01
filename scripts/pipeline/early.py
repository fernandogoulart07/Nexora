import json,time,sys,bisect,os
from concurrent.futures import ThreadPoolExecutor
from rpc import *
from gk import get
ZERO='0x0000000000000000000000000000000000000000'
DEAD={'0x000000000000000000000000000000000000dead',ZERO}
codecache=json.load(open('code.json')) if os.path.exists('code.json') else {}
def is_contract(net,a):
    k=net+a
    if k not in codecache:
        c=code(net,a)
        codecache[k]= (len(c)>2 and not c.startswith('0xef0100'))
    return codecache[k]
def block_at(net,ts):
    lo,hi=1,bn(net)
    while lo<hi:
        m=(lo+hi)//2
        if int(block(net,m)['timestamp'],16)<ts: lo=m+1
        else: hi=m
    return lo
def ecall(net,to,data):
    return call(net,'eth_call',[{'to':to,'data':data},'latest'])
def analyze(w,window_days=5):
    net,tok=w['net'],w['token']
    dec=int(ecall(net,tok,'0x313ce567'),16)
    sup=int(ecall(net,tok,'0x18160ddd'),16)/10**dec
    # hourly prices
    d=get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{w['pool']}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=base&before_timestamp={w['first_ts']+40*86400}")
    hp=sorted((c[0],c[4]) for c in d['data']['attributes']['ohlcv_list'])
    hts=[x[0] for x in hp]
    first_hour_open=min(c[1] for c in sorted(d['data']['attributes']['ohlcv_list'])[:1])
    def price(ts):
        i=bisect.bisect_right(hts,ts)-1
        return first_hour_open if i<0 else hp[i][1]
    t0=w['first_ts']-86400; t1=w['first_ts']+window_days*86400
    b0=block_at(net,t0); b1=block_at(net,t1)
    # fetch logs in chunks of 50k in parallel
    chunks=[(s,min(b1,s+49999)) for s in range(b0,b1+1,50000)]
    with ThreadPoolExecutor(6) as ex:
        parts=list(ex.map(lambda c:logs(net,tok,c[0],c[1]),chunks))
    L=[x for p in parts for x in p]
    if not L: return None
    # block timestamps: interpolate linearly between b0,b1
    def bts(b): return t0+(b-b0)*(t1-t0)/max(1,b1-b0)
    addrs=set()
    ev=[]
    for x in L:
        if len(x['topics'])<3:continue
        f='0x'+x['topics'][1][-40:];t='0x'+x['topics'][2][-40:]
        v=int(x['data'],16)/10**dec if x['data']!='0x' else 0
        ev.append((int(x['blockNumber'],16),f,t,v));addrs.update([f,t])
    addrs-=DEAD
    # contract classification: only addresses that appear
    cnt={}
    for b,f,t,v in ev: cnt[f]=cnt.get(f,0)+1; cnt[t]=cnt.get(t,0)+1
    cand=[a for a in addrs]
    if len(cand)>6000: cand=sorted(cand,key=lambda a:-cnt.get(a,0))[:6000]
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda a:is_contract(net,a),cand))
    isC=lambda a: codecache.get(net+a,False) or a in DEAD
    W={}
    for b,f,t,v in ev:
        ts=bts(b);p=price(ts)
        if isC(f) and not isC(t) and f!=ZERO:   # buy
            r=W.setdefault(t,dict(buy=0,sell=0,first=ts,entry_p=p,nb=0));r['buy']+=v*p;r['nb']+=1;r['first']=min(r['first'],ts)
        elif not isC(f) and isC(t):  # sell
            if f in W: W[f]['sell']+=v*p
    W={a:r for a,r in W.items() if r['buy']>=20}
    cur=w['cur']
    def bal(a):
        try: return int(ecall(net,tok,'0x70a08231'+'0'*24+a[2:]),16)/10**dec
        except Exception: return 0
    with ThreadPoolExecutor(8) as ex:
        bals=dict(zip(W,ex.map(bal,list(W))))
    out=[]
    for a,r in W.items():
        held=bals[a]*cur
        mult=(r['sell']+held)/r['buy']
        out.append(dict(wallet=a,buy=r['buy'],sell=r['sell'],held=held,mult=mult,entry_fdv=r['entry_p']*sup,hours_after=(r['first']-w['first_ts'])/3600,nb=r['nb']))
    return dict(token=w,supply=sup,n_events=len(ev),wallets=out)
if __name__=='__main__':
    W=json.load(open('sel.json'))
    sel=[w for w in W if w['mult_peak']>=float(sys.argv[1]) and w['net'] in ('base','bsc','eth')][:int(sys.argv[2])]
    res=json.load(open('early.json')) if os.path.exists('early.json') else {}
    for w in sel:
        k=w['net']+':'+w['token']
        if k in res: continue
        t=time.time()
        try:
            r=analyze(w)
        except Exception as e:
            print('ERR',w['name'],str(e)[:200],flush=True);continue
        res[k]=r
        json.dump(res,open('early.json','w'));json.dump(codecache,open('code.json','w'))
        print(w['net'],w['name'][:25],'events',r and r['n_events'],'wallets',r and len(r['wallets']),round(time.time()-t),'s',flush=True)
