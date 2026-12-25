"""What happened to $PARICHKA after the alert of case 012: read on Robinhood Chain (the swaps of its pool and every transfer), compared with data/research/parichka-holders-2026-12-24.json.
    python3 read.py → data/research/parichka-fall-2026-12-25.json (about 15 s; the RPC of the chain, no key)      "newWallets": the ones nothing had ever touched before the launch, counted once and kept in the file"""
import bisect, collections as C, concurrent.futures as cf, datetime as D, json, os, sys
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path[:0] = [R_ + '/scripts/radar', R_ + '/scripts']; import rpc
OUT = R_ + '/data/research/parichka-fall-2026-12-25.json'; R = json.load(open(R_ + '/data/research/parichka-holders-2026-12-24.json')); OLD = json.load(open(OUT)) if os.path.exists(OUT) else {}
T='0x402c2a9d5a97b89381c5159006113735c9b7e9b3'; PM='0x8366a39cc670b4001a1121b8f6a443a643e40951'; PID='0x6564040df39f75daea3dbdf293c4bfcf2360866d94afa0f52d55e2dea3ea9ae3'
head=int(rpc.call('robinhood','eth_blockNumber',[]),16)-60
b=rpc.call('robinhood','eth_getBlockByNumber',[hex(head),False]); ht = int(b["timestamp"], 16)
L=145_808_000
def logs(addr,topics,lo,hi):
    try: return rpc.call('robinhood','eth_getLogs',[{'address':addr,'topics':topics,'fromBlock':hex(lo),'toBlock':hex(hi)}])
    except rpc.RangeTooLarge:
        m=(lo+hi)//2; return logs(addr,topics,lo,m)+logs(addr,topics,m+1,hi)
def wins(a):  # finer near the launch
    e=[L,L+4000,L+10000,L+20000,L+40000,L+80000,L+160000,L+320000,head+1]; e=[x for x in e if x<=head]+[head+1]; return list(zip(e,[x-1 for x in e[1:]]))
jobs=[('tr',T,[rpc.TRANSFER],w) for w in wins(0)]+[('pool',PM,[None,PID],w) for w in wins(0)]
out={'tr':[],'pool':[]}
with cf.ThreadPoolExecutor(4) as ex:
    for (k,*_),r in zip(jobs,ex.map(lambda j:logs(j[1],j[2],*j[3]),jobs)): out[k]+=r
tr, pool = out['tr'], out['pool']
PM='0x8366a39cc670b4001a1121b8f6a443a643e40951'; Z='0x'+'0'*40; LOCK=R['holders']['platform_contract']; FEE=R['holders']['fee_wallet']; HOOK='0xe5e702641ea86f4ae6cc3cdaed2b886f976be044'; NC={PM,Z,LOCK,FEE,HOOK}
SW='0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f'; ML='0xf208f4912782fd25c7f114ca3723a2d5dd6f3bcc3ac8db5af63baa85f711d5ec'
L0=min(int(l['blockNumber'],16) for l in tr); pts=sorted(set(range(L0,L0+12000,1500))|set(range(L0,head,8000))|{head})
bl=rpc.batch('robinhood',[('eth_getBlockByNumber',[hex(b),False]) for b in pts],fast=True); P=[(b,int(x['timestamp'],16)) for b,x in zip(pts,bl) if x]; X=[p[0] for p in P]
def tm(b): i=min(max(bisect.bisect_right(X,b)-1,0),len(P)-2); (a,ta),(c,tc)=P[i],P[i+1]; return ta+(b-a)*(tc-ta)/(c-a)
f=lambda t:D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
sg=lambda h:(lambda v:v-2**256 if v>>255 else v)(int(h,16))
sw=sorted((int(l['blockNumber'],16),int(l['logIndex'],16),l['transactionHash'],sg(l['data'][66:130])/1e6,(int(l['data'][130:194],16)/2**96)**2*1e21,int(l['data'][194:258],16)) for l in pool if l['topics'][0]==SW)
liq=[l['transactionHash'] for l in pool if l['topics'][0]==ML]; assert len(liq)==1 and len({x[5] for x in sw})==1
rows=sorted((int(l['blockNumber'],16),int(l['logIndex'],16),rpc.unpad(l['topics'][1]),rpc.unpad(l['topics'][2]),int(l['data'],16)/1e18,l['transactionHash']) for l in tr)
A=145950537; hi=max(sw,key=lambda x:x[4]); last=sw[-1]; aft=[x for x in sw if x[0]>hi[0]]; lo=min(aft,key=lambda x:x[4]); at=lambda b:[x[4] for x in sw if x[0]<=b][-1]
bal=C.Counter(); snap={}; i=0
for n,b in (('ath',hi[0]),('alert',A),('now',head)):
    while i<len(rows) and rows[i][0]<=b: bal[rows[i][2]]-=rows[i][4]; bal[rows[i][3]]+=rows[i][4]; i+=1
    snap[n]=dict(bal)
own=lambda n,ws=None:[w for w,v in snap[n].items() if v>1 and w not in NC and (ws is None or w in ws)]
usd=lambda n,m:[w for w,v in snap[n].items() if w not in NC and v*{'alert':at(A),'now':last[4]}[n]/1e9>=m]
N=set(OLD['newWallets']['wallets']); op=set([R['launcher']]+[g['a'] for g in R['group']]); big,sec=R['holders']['linked_pair']
SN=['0x8a2a3d6fcefd9427ac46b07c91d21207aaa0e168','0x82df65a563a7fae1d54c205f70ac196980b18547','0xac6f8a5c00d924bf65ad5bb6c5497c0ad83405d0','0x4082d3115083163352bbf0f59bcd4486a6e5badc','0x64b88199f81d00e5a988d444d6648734f8bc06e3','0xdfd330fce915b56b3936fef8194a2d5861154be8','0xdea857e0896837a624b810e255f9b3848adc8efe']
sh=lambda n,ws:round(sum(snap[n].get(w,0) for w in ws)/1e7,3)
opl=max(r[0] for r in rows if r[2] in op); btx='0xa6a790dc00c20605f8ecc9924abf094a700bb34027bdce227cfadfe4526535c4'; k=[i for i,x in enumerate(sw) if x[2]==btx]; bt=int(rpc.call('robinhood','eth_getBlockByNumber',[hex(sw[k[0]][0]),False])['timestamp'],16)
fb={}
for r in rows: fb.setdefault(r[3],r[0])
six=[x for x in sw if tm(x[0])>=ht-6*3600]; tid=R['withoutThePool']['ponsLocker']['nft']
POSM=None
rc=rpc.call('robinhood','eth_getTransactionReceipt',[liq[0]]); 
for l in rc['logs']:
    if l['topics'][0]==rpc.TRANSFER and len(l['topics'])==4 and int(l['topics'][3],16)==tid: POSM=l['address']
o=rpc.call('robinhood','eth_call',[{'to':POSM,'data':'0x6352211e'+hex(tid)[2:].rjust(64,'0')},'latest']); owner='0x'+o[-40:]
px=[]; 
for x in sw:
    t=tm(x[0])
    px.append((t,x[4]))
def thin(a,b,n):
    q=[p for p in px if a<=p[0]<=b]; out=[]; s=(b-a)/n
    for j in range(n):
        z=[p for p in q if a+j*s<=p[0]<a+(j+1)*s]
        if z: m=max(z,key=lambda p:p[1]); w=min(z,key=lambda p:p[1]); out+= sorted([(round(m[0]),round(m[1])),(round(w[0]),round(w[1]))])
    return out
byt=C.defaultdict(C.Counter); 
for r in rows: byt[r[5]][r[2]]-=r[4]; byt[r[5]][r[3]]+=r[4]
def flow(ws,a,b):
    s=b_=0
    for tx,g in TX.items():
        if not(a<g[0]<=b): continue
        d=byt[tx]; tok=abs(g[2]); 
        for w in ws:
            v=d.get(w,0)
            if v and tok: u=abs(g[1])*min(1,abs(v)/tok); (s:=s+u) if v<0 else (b_:=b_+u)
    return round(s),round(b_)
TX={}
for l in pool:
    if l['topics'][0]!=SW: continue
    z=TX.setdefault(l['transactionHash'],[int(l['blockNumber'],16),0,0]); z[1]+=sg(l['data'][66:130])/1e6; z[2]+=sg(l['data'][2:66])/1e18
net=lambda a,b:round(sum(x[3] for x in sw if a<x[0]<=b))
F1=op|{big,sec}|N|set(SN)
mo=lambda a,b:{'netOutOfThePool':net(a,b),'flaggedSold':flow(F1,a,b)[0],'flaggedBought':flow(F1,a,b)[1],'launchWalletsSold':flow(op,a,b)[0]}
buyers=[w for w in own('now') if fb[w]>A]
d={'note':'PARICHKA: the fall after the alert of case 012. Read on Robinhood Chain; an address is not a person.','token':R['token'],'readBlock':head,'readAt':f(ht),'alertAt':'2026-12-24T22:06Z',
 'ath':{'t':f(tm(hi[0])),'mcap':round(hi[4]),'tx':hi[2]},'alert':{'mcap':round(at(A))},'low':{'t':f(tm(lo[0])),'mcap':round(lo[4]),'tx':lo[2]},'now':{'mcap':round(last[4])},
 'fromAthPct':round((last[4]/hi[4]-1)*100,1),'fromAlertPct':round((last[4]/at(A)-1)*100,1),'fromLowPct':round((last[4]/lo[4]-1)*100,1),
 'launchWallets':{'n':len(op),'lastSale':f(tm(opl)),'mcapThen':round(at(opl)),'pct':{'ath':sh('ath',op),'now':sh('now',op)}},
 'bigHolder':{'wallet':big,'pct':{'alert':sh('alert',[big]),'now':abs(sh('now',[big]))},'sale':{'tx':btx,'t':f(bt),'usd':round(sum(sw[i][3] for i in k)),'from':round(sw[k[0]-1][4]),'to':round(sw[k[-1]][4])},'second':{'wallet':sec,'pct':sh('now',[sec])}},
 'newWallets':{'wallets':sorted(N),'inAtAlert':len(own('alert',N)),'inNow':len(own('now',N)),'pct':{'alert':sh('alert',N),'now':sh('now',N)}},
 'snipers':{'n':len(SN),'out':sum(snap['now'].get(w,0)<=1 for w in SN),'pct':{'alert':sh('alert',SN),'now':sh('now',SN)},'correction':'the evening reading counted 8 with 4.19%: one of them, '+FEE+', only collects trading fees'},
 'liquidity':{'changesSinceOpening':len(liq)-1,'nft':tid,'owner':owner,'isPonsLocker':owner==LOCK},
 'holders':{'now':len(own('now')),'now1usd':len(usd('now',1)),'alert1usd':len(usd('alert',1)),'boughtAfterAlertStillIn':len(buyers)},
 'last6h':{'trades':len(six),'buys':sum(x[3]<0 for x in six),'usd':round(sum(abs(x[3]) for x in six))},'money':{'topToLastLaunchSale':mo(hi[0],opl),'alertToNow':mo(A,head)},'px':thin(tm(L0),ht,220)}
s=d['bigHolder']['sale']; s['pct']=round((s['to']/s['from']-1)*100,1); s['others']='34 s earlier another holder, not on the list, sold 2.92% (58K to 43K)'
json.dump(d, open(OUT, 'w'), separators=(',', ':')); print(json.dumps({k:v for k,v in d.items() if k!='px'},default=str)[:4200]); print(len(d['px']),POSM)

