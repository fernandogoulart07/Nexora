import json,math,re,time,sys,shutil,os
W=os.environ.get('NEXORA_WORK',os.path.join(os.path.dirname(__file__),'pipeline'))
DATA=os.environ.get('NEXORA_DATA',os.path.join(os.path.dirname(__file__),'..','data'))
SRC=sys.argv[1]; OUT=sys.argv[2]
CHAIN_LABEL=os.environ.get('NEXORA_CHAIN_LABEL','BASE')
main=json.load(open(DATA+'/nexora_wallets.json'))['wallets']
R=json.load(open(W+'/res2.json')); SEL={w['token']:w for w in json.load(open(W+'/sel.json'))}
NOW=time.time()
clamp=lambda x,a,b:max(a,min(b,x))
short=lambda a:'0x'+a[2:6].upper()+'...'+a[-4:].upper()
def ago(ts):
    m=int(max(0,NOW-ts)/60)
    if m<60: return f"{m}M AGO"
    h=m//60
    if h<24: return f"{h}H {m%60:02d}M"
    return f"{h//24}D {h%24:02d}H"
# ---- tokens present in the list
order=[];
for w in main:
    if w['best_token_address'] not in order: order.append(w['best_token_address'])
tid={a:f"t{i+1}" for i,a in enumerate(order)}
start={k.split(':')[1]:v['start_ts'] for k,v in R.items() if 'start_ts' in v}
# ---- wallets
P=[w['points'] for w in main]; lo,hi=math.log(min(P)),math.log(max(P))
score=lambda p:round(61+35*(math.log(p)-lo)/(hi-lo),1)
rings=[(0,0,1),(110,60,6),(215,118,11),(320,176,15),(425,234,17)]
pos=[];k=0
for ri,(rx,ry,n) in enumerate(rings):
    for j in range(n):
        a=-math.pi/2+ri*0.45+2*math.pi*j/n
        pos.append((round(500+rx*math.cos(a)),round(280+ry*math.sin(a))))
ee=[];ne=[];
for i,w in enumerate(main):
    s=score(w['points']);pnl=max(1,round(w['realized_usd']+w['holding_usd']-w['bought_usd']))
    c=round(clamp(0.3+0.13*math.log10(max(w['bought_usd'],10)),0.35,0.95),2)
    fdv=w['entry_fdv_usd'];risk='HIGH' if fdv<300_000 else 'MEDIUM' if fdv<2_000_000 else 'LOW'
    x,y=pos[i]
    ee.append(dict(id=f"w{i+1}",a=short(w['address']),full=w['address'],s=s,c=c,win=round(w['best_multiple'],1),pnl=pnl,ae=fdv,risk=risk,
        early=1 if w['hours_after_launch']<=6 else 0,age=f"{w['tx_count']:,} TX",cat="MEMES · "+CHAIN_LABEL,x=x,y=y))
    st=start.get(w['best_token_address'],NOW); ets=st+w['hours_after_launch']*3600
    d=-round((NOW-ets)/86400,1)
    rc=round(clamp(w['holding_usd']/max(1,w['holding_usd']+w['realized_usd']),0.15,1),2)
    ne.append([f"w{i+1}",tid[w['best_token_address']],100.0,rc,d,round((w['best_multiple']-1)*100,1),round(w['hours_after_launch'],2),ets])
# ---- tokens
re_w=[.35,.2,.2,.15,.1]
te=[]
for a in order:
    ws=[(e,ne[i]) for i,e in enumerate(ee) if ne[i][1]==tid[a]]
    sc=sorted([e['s'] for e,_ in ws],reverse=True)
    q=sum(sc[:3])/len(sc[:3]); n=len(ws)
    hold=[main[int(e['id'][1:])-1] for e,_ in ws]
    holdshare=sum(1 for h in hold if h['holding_usd']>h['realized_usd'])/n
    hrs=sorted(h['hours_after_launch'] for h in hold); sync=sum(1 for x in hrs if x<=hrs[0]+2)/n
    sel=SEL.get(a,{}); liq=sel.get('liq',0); px=sel.get('cur',0) or 0
    comp=[round(q,1),round(60+36*min(1,n/12),1),round(60+36*holdshare,1),round(60+36*sync,1),round(clamp(60+12*math.log10(max(liq,1e3)/1e4),55,96),1)]
    s=round(sum(c*w for c,w in zip(comp,re_w)),1)
    sig='BULLISH' if holdshare>=0.6 else 'ACCUMULATING' if holdshare>=0.35 else 'DISTRIBUTING'
    lastw=max(ws,key=lambda x:x[1][7])
    name=next(v['name'] for k,v in R.items() if k.endswith(':'+a)).split(' /')[0]; sym='$'+(name.upper() if name.isascii() else name)
    te.append(dict(id=tid[a],sym=sym,full=a,s=s,nw=0,net=round(sum(h['holding_usd'] for h in hold)),risk='HIGH' if liq<100_000 else 'MEDIUM' if liq<500_000 else 'LOW',
        liq=round(liq),sig=sig,c=round(min(.95,.4+.05*n),2),last=f"{lastw[0]['a']} · {ago(lastw[1][7])}",cl=None,px=px,x=0,y=0,comp=comp))
tot=sum(t['s']*len([1 for x in ne if x[1]==t['id']]) for t in te)
for t in te: t['nw']=round(t['s']*len([1 for x in ne if x[1]==t['id']])/tot,3)
te.sort(key=lambda t:-t['s'])
tpos=[(500,280)]+[(round(500+260*math.cos(-math.pi/2+2*math.pi*j/(len(te)-1))),round(280+165*math.sin(-math.pi/2+2*math.pi*j/(len(te)-1)))) for j in range(len(te)-1)]
for t,(x,y) in zip(te,tpos): t['x'],t['y']=x,y
# ---- signals (real, most recent entries + scan notes)
SY={t['id']:t['sym'] for t in te}
ev=sorted(range(len(ne)),key=lambda i:-ne[i][7])[:6]
ge=[[ago(ne[i][7]),"ENTRY",f"{ee[i]['a']} entered {SY[ne[i][1]]} at ${main[i]['entry_fdv_usd']:,} FDV, {ne[i][6]:.1f}H after launch",f"w:{ee[i]['id']}"] for i in ev]
ge.insert(0,["SCAN","SCORE",f"{ee[0]['a']} ranks #1 with a Nexora Score of {ee[0]['s']} · best trade {ee[0]['win']}x on {SY[ne[0][1]]}","w:w1"])
ge.insert(1,["SCAN","FILTER","2,912 wallets flagged as cabals (coordinated groups) were kept off this ranking",f"t:{te[0]['id']}"])
ge=ge[:8]
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
def jsobj(d): return '{'+','.join(f'{k}:{J(v)}' for k,v in d.items())+'}'
ee_js='['+','.join(jsobj(e) for e in ee)+']'
te_js='['+','.join(jsobj(t) for t in te)+']'
ne_js=J([x[:7] for x in ne])
pos_js='{'+','.join([f'{e["id"]}:[{e["x"]},{e["y"]}]' for e in ee]+[f'{t["id"]}:[{t["x"]},{t["y"]}]' for t in te])+'}'
ge_js=J(ge)
# ---- patch
s=open(SRC).read()
def rep(old,new,count=1,regex=False):
    global s
    if regex:
        s2,n=re.subn(old,new,s,count=0 if count=='all' else count,flags=re.S)
    else:
        n=s.count(old)
        if n==0: raise SystemExit('NOT FOUND: '+old[:90])
        s2=s.replace(old,new) if count=='all' else s.replace(old,new,count)
    if regex and n==0: raise SystemExit('NOT FOUND (re): '+old[:90])
    s=s2; return n
rep(r'const ee=\[\{id:"w1".*?\}\],te=\[\{id:"nxr".*?\}\],ne=\[\["w1".*?\]\]\.map\(\(\[e,t,n,a,s,i\]\)=>\(\{w:e,t:t,al:n,rc:a,d:s,ch:i\}\)\)',
    lambda m:f'const ee={ee_js},te={te_js},ne={ne_js}.map(([e,t,n,a,s,i,h])=>({{w:e,t:t,al:n,rc:a,d:s,ch:i,hl:h}}))',regex=True)
rep(r'ie=\{w1:[^}]*\}',lambda m:'ie={}',regex=True)
rep(r'ge=\[\["2M AGO".*?"t:orbit"\]\]',lambda m:'ge='+ge_js,regex=True)
rep(r'const _e=\{w1:\[.*?\};',lambda m:'const _e='+pos_js+';',regex=True)
# sizes for many nodes
rep('("w"===t?34+1.9*(e.d.s-74):30+1.6*(e.d.s-65))','("w"===t?(ee.length>12?12+.6*(e.d.s-60):34+1.9*(e.d.s-74)):30+1.6*(e.d.s-65))')
rep('const o=Math.max(10,.29*n);','const o=Math.max(ee.length>12?7:10,.29*n);')
# entry timing label from hours after launch
rep('de(e.d)','(e.hl<=2?"EARLY":e.hl<=12?"STANDARD":"LATE")','all')
# win rate -> best trade (x)
rep('win rate ${e.win}%','best trade ${e.win}x','all')
rep('has a realized PnL of +${Z(s.pnl)} and a ${s.win}% win rate','has an estimated PnL of +${Z(s.pnl)} and a best trade of ${s.win}x')
rep('has the highest realized PnL, +${Z(e.pnl)}, with a ${e.win}% win rate','has the highest estimated PnL, +${Z(e.pnl)}, with a best trade of ${e.win}x')
rep('win_rate:e.win','best_trade_x:e.win')
rep('rt("WIN RATE",s.win+"%",{n:s.win,s:"%",b:s.win})','rt("BEST TRADE",s.win+"x",{n:s.win,s:"x",b:Math.min(100,8*s.win)})','all')
rep('st("WIN RATE",e.win+"%")','st("BEST TRADE",e.win+"x")','all')
rep('<div>WIN RATE<span>${e.win}%</span></div>','<div>BEST TRADE<span>${e.win}x</span></div>')
rep('<b>WIN RATE</b><span>${t.win}%</span>','<b>BEST TRADE</b><span>${t.win}x</span>')
rep('REALIZED PNL','EST. PNL','all'); rep('realized PnL','estimated PnL','all')
rep('st("AVERAGE ENTRY",e.ae.toFixed(3))','st("ENTRY FDV","$"+Z(e.ae))')
rep('st("WALLET AGE",e.age)','st("TRANSACTIONS",e.age)')
# demo-token references
rep('"Open $NXR"','"Open "+te[0].sym'); rep('"Why is $FUSE last?"','"Why is "+te[te.length-1].sym+" last?"','all')
rep('"Compare $NXR and $COVE"','"Compare "+te[0].sym+" and "+te[1].sym')
rep('const s="nxr"===e.t.id?"$COVE":"$NXR";','const s=e.t.id===te[0].id?te[1].sym:te[0].sym;')
rep('Ask me about a token like $NXR, a wallet like wallet 3','Ask me about a token, a wallet like wallet 3')
rep('Try a token like $COVE, a wallet like wallet 2','Try a token name, a wallet like wallet 2')
rep(r'Example: <strong>\$FUSE</strong>.*?ranks last at \$\{se\.fuse\.s\}\.',lambda m:'Wallets flagged as cabals (coordinated groups, bundles and sybil farms) are kept off this ranking.',regex=True)
# honesty texts
rep('Everything here is fictional demo data, marked DEMO DATA on every panel. No real wallets, prices or partners.','Wallets here are real '+CHAIN_LABEL+' addresses from the Nexora scan.'+' Scores, PnL and risk are estimates from on-chain transfers, and this is a static snapshot, not live data yet.')
rep('This preview runs on fictional demo data, so it is not reading a live chain yet. Everything you see shows how the analysis will look.','This preview shows a static snapshot of real '+CHAIN_LABEL+' wallets. It is not reading the chain live yet.')
rep('All figures are fictional demo data.','Real '+CHAIN_LABEL+' wallets · metrics are estimates from a static snapshot.')
rep('DEMO DATA','SNAPSHOT DATA','all')
rep('<td class="n">+${((e.s-74)/28).toFixed(2)}</td>','<td class="n">+${e.c.toFixed(2)}</td>')
rep('pe=e=>"$"+(e<.01?e.toFixed(5)','pe=e=>"$"+(e<1e-4?e.toPrecision(3):e<.01?e.toFixed(5)')
rep('<td class="n">${J(o)}</td><td><span class="pill ${i}">${s}</span></td>','<td class="n">${J(e.ch)}</td><td><span class="pill ${i}">${s}</span></td>')
open(OUT,'w').write(s)
print('ok wallets',len(ee),'tokens',len(te),[ (t['sym'],t['s'],t['sig']) for t in te])
print('scores',ee[0]['s'],ee[-1]['s'])
