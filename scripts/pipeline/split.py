import json,math,collections,csv,os
DATA=os.environ.get('NEXORA_DATA','../../data')
from concurrent.futures import ThreadPoolExecutor
from rpc import call
from gk import get
R=json.load(open('res2.json'));SEL={w['net']+':'+w['token']:w for w in json.load(open('sel.json'))}
clamp=lambda x,a,b:max(a,min(b,x))
# robust peak: max close among hourly candles with volume >= $500
def robust_peak(k,r):
    w=SEL[k];h=get(f"https://api.geckoterminal.com/api/v2/networks/{w['net']}/pools/{w['pool']}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=base&before_timestamp={r['start_ts']+30*86400}")
    c=h['data']['attributes']['ohlcv_list'] if h else []
    cl=[x[4] for x in c if x[5]>=500]
    return (max(cl) if cl else 0)*r['supply'] or r['peak_fdv']
hits=collections.defaultdict(list);tok={};groups=collections.defaultdict(list);ingroup=collections.defaultdict(set)
for k,r in R.items():
    if 'wallets' not in r: continue
    ws=r['wallets'];peak=robust_peak(k,r)
    name=r['name'].split(' /')[0]
    tok[k]=dict(name=name,address=k.split(':')[1],chain=r['net'],peak_fdv=round(peak),buyers=len(ws))
    key=lambda w:(w['nb'],w['ns'],round(math.log10(max(w['buy'],1))*5))
    grp=collections.Counter(key(w) for w in ws)
    for w in ws:
        bot=w['nb']+w['ns']>100
        size=clamp(math.log10(w['buy']/20+1)/2,0.1,1)
        g=clamp(math.log2(max(w['mult'],1e-3)),-2,10)
        early=clamp(math.log10(max(peak,1)/max(w['entry_fdv'],1)),0,3)
        cheap=1+0.5*clamp(math.log10(1_000_000/max(w['entry_fdv'],1)),0,2)
        s=g*size*(0.5+early)*cheap if g>0 else g*size*0.5
        h=dict(t=k,s=s,mult=w['mult'],buy=w['buy'],sell=w['sell'],held=w['held'],fdv=w['entry_fdv'],h=w['hours'],nb=w['nb'],ns=w['ns'],bot=bot)
        hits[w['wallet']].append(h)
        if (w['nb']>=3 or w['ns']>=2) and grp[key(w)]>=4:
            gid=f"{name}-{w['nb']}c{w['ns']}v-{key(w)[2]}"
            groups[gid].append((w['wallet'],h));ingroup[w['wallet']].add(gid)
# multi-token cabal: pairs entering within 120s of each other in >=2 tokens
first=collections.defaultdict(dict)
for a,H in hits.items():
    for h in H: first[h['t']][a]=R[h['t']]['start_ts']+h['h']*3600
multi={a for a,H in hits.items() if len(H)>=2}
pair=collections.Counter()
for k,fb in first.items():
    L=sorted((t,a) for a,t in fb.items() if a in multi)
    for i in range(len(L)):
        j=i+1
        while j<len(L) and L[j][0]-L[i][0]<=120: pair[tuple(sorted((L[i][1],L[j][1])))]+=1;j+=1
adj=collections.defaultdict(set)
for (a,b),n in pair.items():
    if n>=2: adj[a].add(b);adj[b].add(a)
seen=set();mc=0
for a in list(adj):
    if a in seen: continue
    comp=[];st=[a]
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x);comp.append(x);st+=adj[x]
    if len(comp)>=3:
        mc+=1;gid=f"MULTI-{mc}"
        for x in comp: groups[gid].append((x,max(hits[x],key=lambda h:h['s'])));ingroup[x].add(gid)

# ---------- fingerprint cabals (tx-count + timing) ----------
def _pts(a):
    H=hits[a];win=[h for h in H if h['mult']>1.5]
    return sum(h['s'] for h in H)*(1+0.5*max(0,len(win)-1))
pre=[a for a in hits if not ingroup[a] and not any(h['bot'] for h in hits[a])]
pre.sort(key=lambda a:-_pts(a));pre=pre[:1500]
import os
NC=json.load(open('nonce.json')) if os.path.exists('nonce.json') else {}
need=[a for a in pre if a not in NC]
with ThreadPoolExecutor(8) as ex:
    for a,n in zip(need,ex.map(lambda a:int(call(tok[hits[a][0]['t']]['chain'],'eth_getTransactionCount',[a,'latest']),16) ,need)): NC[a]=n
json.dump(NC,open('nonce.json','w'))
E=[(a,h) for a in pre for h in hits[a] if h['buy']>=500 and NC.get(a,-1)>=0]
par={}
def find(x):
    while par.setdefault(x,x)!=x: par[x]=par[par[x]];x=par[x]
    return x
def union(a,b): par[find(a)]=find(b)
link=collections.Counter();tight=set()
for i in range(len(E)):
    a,ha=E[i];na=NC[a]
    for j in range(i+1,len(E)):
        b,hb=E[j];nb_=NC[b]
        if a==b: continue
        if ha['t']==hb['t'] and abs(ha['h']-hb['h'])<=0.1 and max(ha['buy'],hb['buy'])/min(ha['buy'],hb['buy'])<=1.3 and min(na,nb_)>=20 and abs(na-nb_)<=max(5,0.04*max(na,nb_)):
            tight.add(a);tight.add(b);union(a,b);continue
        big=ha['buy']>=3000 and hb['buy']>=3000 and ha['h']<=2 and hb['h']<=2 and 100<=min(na,nb_) and max(na,nb_)<=5000
        if big and abs(na-nb_)<=0.08*max(na,nb_): union(a,b);continue
        if abs(na-nb_)>max(5,0.04*max(na,nb_)): continue
        if ha['t']==hb['t'] and abs(ha['h']-hb['h'])<=2: union(a,b)
        if ha['t']==hb['t'] and abs(ha['h']-hb['h'])<=0.1 and max(ha['buy'],hb['buy'])/min(ha['buy'],hb['buy'])<=1.3 and min(na,nb_)>=20: tight.add(a);tight.add(b);union(a,b)
comp=collections.defaultdict(list)
for a in {x for x,_ in E}:
    if a in par: comp[find(a)].append(a)
fp=0
for root,mem in comp.items():
    if len(mem)<4 and not (len(mem)>=2 and all(a in tight for a in mem)): continue
    fp+=1;gid=f"FINGERPRINT-{fp}"
    for a in mem: groups[gid].append((a,max(hits[a],key=lambda h:h['s'])));ingroup[a].add(gid)
# fresh-wallet launch snipers: nonce<50, entry <=6 min, buy>=$1000, >=4 per token
sn=collections.defaultdict(list)
for a in pre:
    if NC.get(a,999)<50:
        for h in hits[a]:
            if h['h']<=0.1 and h['buy']>=1000: sn[h['t']].append((a,h))
for t,mem in sn.items():
    if len(mem)>=4:
        gid=f"SNIPER-{tok[t]['name']}"
        for a,h in mem: groups[gid].append((a,h));ingroup[a].add(gid)
fr=collections.defaultdict(list)
for a in pre:
    if NC.get(a,999)<=20:
        for h in hits[a]:
            if h['buy']>=150: fr[h['t']].append((a,h))
ff=0
for t,mem in fr.items():
    P={};F=lambda x:(P.setdefault(x,x)==x and x) or F(P[x])
    def U(x,y): P[F(x)]=F(y)
    for i in range(len(mem)):
        for j in range(i+1,len(mem)):
            (a,ha),(b,hb)=mem[i],mem[j]
            if abs(ha['h']-hb['h'])<=1 and max(ha['buy'],hb['buy'])/min(ha['buy'],hb['buy'])<=1.5: U(a,b)
    C=collections.defaultdict(list)
    for a,h in mem: C[F(a)].append((a,h))
    for m in C.values():
        if len(m)>=4:
            ff+=1;gid=f"FRESHFARM-{tok[t]['name']}-{ff}"
            for a,h in m: groups[gid].append((a,h));ingroup[a].add(gid)
print('fresh farms',ff)
print('fingerprint groups',fp,'sniper groups',sum(1 for m in sn.values() if len(m)>=4))
def points(a):
    H=hits[a];win=[h for h in H if h['mult']>1.5]
    return sum(h['s'] for h in H)*(1+0.5*max(0,len(win)-1)),len(win)
def nonce(a,net=None):
    net=net or tok[hits[a][0]['t']]['chain']
    try: return int(call(net,'eth_getTransactionCount',[a,'latest']),16)
    except Exception: return -1
def row(a,rank=None):
    p,wins=points(a);best=max(hits[a],key=lambda h:h['s'])
    return dict(rank=rank,address=a,chain=tok[best['t']]['chain'],points=round(p,2),best_token=tok[best['t']]['name'],
        best_token_address=tok[best['t']]['address'],best_multiple=round(best['mult'],2),entry_fdv_usd=round(best['fdv']),
        bought_usd=round(best['buy'],2),realized_usd=round(best['sell'],2),holding_usd=round(best['held'],2),
        hours_after_launch=round(best['h'],2),tokens_traded=len(hits[a]),winning_tokens=wins)
# ---------- MAIN 50 (no cabal) ----------
clean=[a for a in hits if not ingroup[a] and not any(h['bot'] for h in hits[a])]
clean.sort(key=lambda a:-points(a)[0])
pool=clean[:500]
NN={a:NC.get(a) if a in NC else nonce(a) for a in pool}
pool=[a for a in pool if 0<=NN[a]<30000]
for CAP in range(10,60,2):
    per=collections.Counter();main=[]
    for a in pool:
        bt=max(hits[a],key=lambda h:h['s'])['t']
        if points(a)[1]<2 and per[bt]>=CAP: continue
        per[bt]+=1;main.append(a)
        if len(main)==50: break
    if len(main)==50: break
main_rows=[]
for i,a in enumerate(main,1):
    r=row(a,i);r['tx_count']=NN[a];main_rows.append(r)
# ---------- merge overlapping groups (>=30% of the smaller one) ----------
gids=[g for g,m in groups.items() if len({a for a,_ in m})>=4 or g.split('-')[0] in ('MULTI','FINGERPRINT')]
mem={g:{a for a,_ in groups[g]} for g in gids}
P={g:g for g in gids}
def F(x):
    while P[x]!=x: P[x]=P[P[x]];x=P[x]
    return x
owner=collections.defaultdict(list)
for g in gids:
    for a in mem[g]: owner[a].append(g)
ov=collections.Counter()
for a,gs in owner.items():
    for i in range(len(gs)):
        for j in range(i+1,len(gs)): ov[tuple(sorted((gs[i],gs[j])))]+=1
for (x,y),n in ov.items():
    if n>=0.3*min(len(mem[x]),len(mem[y])): P[F(x)]=F(y)
merged=collections.defaultdict(list);mtypes=collections.defaultdict(set)
for g in gids:
    r=F(g);merged[r]+=groups[g];mtypes[r].add(g.split('-')[0] if g.split('-')[0] in ('MULTI','FINGERPRINT','SNIPER','FRESHFARM') else 'PATTERN')
groups={('+'.join(sorted(mtypes[r]))+'|'+r) if len(mtypes[r])>1 else r:v for r,v in merged.items()}
# ---------- CABAL PACKAGE ----------
cab=[]
for gid,mem in groups.items():
    kinds=gid.split('|')[0].split('+') if '|' in gid else [gid.split('-')[0] if gid.split('-')[0] in ('MULTI','FINGERPRINT','SNIPER','FRESHFARM') else 'PATTERN']
    special=kinds!=['PATTERN']
    addrs=list(dict.fromkeys(a for a,_ in mem))
    lead=max(addrs,key=lambda a:(points(a)[0],max(h['buy'] for h in hits[a])))
    hs=list({a:h for a,h in mem}.values())
    cab.append(dict(group_id=gid,type=' + '.join({'MULTI':'multi-token','FINGERPRINT':'tx-fingerprint','SNIPER':'launch-sniper','FRESHFARM':'fresh-wallet-farm','PATTERN':'same-pattern'}[k] for k in kinds),
        token=', '.join(sorted({tok[h['t']]['name'] for h in hs})),
        token_address=None if len({h['t'] for h in hs})>1 else tok[hs[0]['t']]['address'],
        size=len(addrs),pattern=(f"{hs[0]['nb']} compras / {hs[0]['ns']} vendas" if not special else '; '.join({'MULTI':'entram juntas em varios tokens','FINGERPRINT':'numero de transacoes quase identico + entrada no mesmo periodo','SNIPER':'carteiras novas (<50 tx) comprando nos primeiros 6 min','FRESHFARM':'carteiras novas (<=20 tx) com compras de tamanho parecido na mesma hora','PATTERN':'mesmo padrao de compras/vendas'}[k] for k in kinds)),
        total_bought_usd=round(sum(h['buy'] for h in hs)),total_realized_usd=round(sum(h['sell'] for h in hs)),
        total_holding_usd=round(sum(h['held'] for h in hs)),median_multiple=round(sorted(h['mult'] for h in hs)[len(hs)//2],2),
        first_entry_hours=round(min(h['h'] for h in hs),2),principal=row(lead),
        members=[dict(address=a,points=round(points(a)[0],2),principal=(a==lead)) for a in sorted(addrs,key=lambda a:-points(a)[0])]))
cab.sort(key=lambda g:-(g['total_realized_usd']+g['total_holding_usd']-g['total_bought_usd']))
for i,g in enumerate(cab,1): g['rank']=i
assert not set(r['address'] for r in main_rows)&{m['address'] for g in cab for m in g['members']}
META=dict(generated_at='2026-12-01',chains=sorted({t['chain'] for t in tok.values()}),tokens_scanned=list(tok.values()),
  method='Compradores iniciais de memecoins vencedoras. Pontos = log2(multiplo de PnL) x tamanho da posicao x bonus de entrada cedo/barata. Minimo US$20; bots (>100 trades no token ou >30k tx) e contratos excluidos.')
json.dump(dict(META,list='principal',wallets=main_rows),open(DATA+'/nexora_wallets.json','w'),indent=1,ensure_ascii=False)
json.dump(dict(META,list='cabalas',cabal_rule='>=4 wallets com o mesmo padrao de compras/vendas e tamanho parecido no mesmo token, ou >=3 wallets que entram juntas (<=120s) em 2+ tokens',groups=cab),open(DATA+'/nexora_cabals.json','w'),indent=1,ensure_ascii=False)
with open(DATA+'/nexora_wallets.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(main_rows[0]));w.writeheader();w.writerows(main_rows)
with open(DATA+'/nexora_cabals.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['group_rank','group_id','type','token','size','pattern','principal','address','points','median_multiple','total_bought_usd','total_realized_usd','total_holding_usd'])
    for g in cab:
        for m in g['members']: w.writerow([g['rank'],g['group_id'],g['type'],g['token'],g['size'],g['pattern'],'SIM' if m['principal'] else '',m['address'],m['points'],g['median_multiple'],g['total_bought_usd'],g['total_realized_usd'],g['total_holding_usd']])
print('CAP',CAP,'main',len(main_rows),'clean pool',len(pool),'cabal groups',len(cab),'cabal wallets',sum(g['size'] for g in cab),'multi',mc)
print(collections.Counter(r['best_token'] for r in main_rows))
for r in main_rows[:12]: print(r['rank'],r['address'],r['points'],r['best_token'],'x',r['best_multiple'],'$',r['entry_fdv_usd'],'tx',r['tx_count'])
print('--- cabalas')
for g in cab[:10]: print(g['rank'],g['group_id'],g['size'],'wallets',g['pattern'],'mult med',g['median_multiple'],'principal',g['principal']['address'])

# ---------- RESERVE (clean wallets left out of the top 50) ----------
mainset=set(main)
_pt=collections.defaultdict(list)
for a in pool:
    if a in mainset: continue
    t=max(hits[a],key=lambda h:h['s'])['t']
    if len(_pt[t])<8: _pt[t].append(a)
res=sorted([a for L in _pt.values() for a in L],key=lambda a:-points(a)[0])
res_rows=[]
for a in res:
    r=row(a);r['tx_count']=NN[a];res_rows.append(r)
json.dump(res_rows,open(DATA+'/nexora_reserve.json','w'),indent=1,ensure_ascii=False)
print('reserve',len(res_rows),'points range',res_rows[0]['points'],res_rows[-1]['points'],'main min',main_rows[-1]['points'])
print(collections.Counter(r['best_token'] for r in res_rows))
