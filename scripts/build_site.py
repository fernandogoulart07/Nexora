import json,math,re,time,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import features
import research_snapshot
import wallets_v3
import mandy_files
DATA=os.environ.get('NEXORA_DATA',os.path.join(os.path.dirname(__file__),'..','data'))
SRC=sys.argv[1]; OUT=sys.argv[2]
main=json.load(open(DATA+'/nexora_wallets.json'))['wallets']
TOK={t['address']:t for t in json.load(open(DATA+'/nexora_tokens.json'))['tokens']}
HOLD={};TRADED={};SNAP=None
if os.path.exists(DATA+'/nexora_holdings.json'):
    _h=json.load(open(DATA+'/nexora_holdings.json'))
    HOLD=_h['wallets'];TRADED=_h.get('traded',{})
    SNAP=_h.get('generated_at')
    for t,v in _h['tokens'].items():
        TOK.setdefault(t,dict(chain=v['chain'],address=t,symbol=v['sym'],name=v['name'],created_ts=int(v['created'] or 0),
            fdv_usd=round(v['fdv']),liquidity_usd=round(v['liq']),price_usd=v['price'],volume_24h_usd=round(v.get('vol24',0)),change_24h_pct=v['chg24']))
# ruído: stablecoins, ativos-ponte das trocas e clones com o mesmo símbolo
ROUTE={'KNTQ','MONTRA'}
is_stable=lambda sym:'USD' in sym.upper()
BEST_BY_SYM={}
for t,v in TOK.items():
    k=v['symbol'].upper(); score=(v.get('liquidity_usd') or 0)+(v.get('volume_24h_usd') or 0)
    if k not in BEST_BY_SYM or score>BEST_BY_SYM[k][1]: BEST_BY_SYM[k]=(t,score)
import unicodedata
def mixed_script(sym):
    """clone por homóglifo: mistura letras latinas com cirílicas/gregas (ex.: 'Pеrp' com 'е' cirílico)"""
    sc=set()
    for ch in sym:
        if ch.isalpha():
            n=unicodedata.name(ch,'')
            sc.add('LATIN' if 'LATIN' in n else 'CYRILLIC' if 'CYRILLIC' in n else 'GREEK' if 'GREEK' in n else 'OTHER')
    return 'LATIN' in sc and bool(sc & {'CYRILLIC','GREEK'})
def ok_token(t,held):
    v=TOK.get(t)
    if not v: return False
    if mixed_script(v['symbol']): return False
    sym=v['symbol'].upper()
    if is_stable(sym) or BEST_BY_SYM[sym][0]!=t: return False
    if not held and sym in ROUTE: return False
    return True
# consenso: quantas das 50 wallets estão ligadas ao token (saldo ou negociação)
CONS=collections.Counter()
for _w in main:
    _a=_w['address'].lower()
    for _t in {h['token'] for h in HOLD.get(_a,[])}|{h['token'] for h in TRADED.get(_a,[])}: CONS[_t]+=1
def quality(t):
    v=TOK[t]; return math.log10((v.get('liquidity_usd') or 0)+1e3)+0.5*math.log10((v.get('volume_24h_usd') or 0)+1e2)
def dead(t):
    v=TOK[t]; return (v.get('volume_24h_usd') or 0)<100 and (v.get('liquidity_usd') or 0)<2000
def relevance(p):
    q=quality(p['token_address']); c=1.5*math.log2(1+CONS[p['token_address']])
    if p['held']: return 10+2*math.log10(max(p['value'],1))+q+c
    days=max(0,(NOW-p.get('last',p['first']))/86400); return q+c+2/(1+days)
def wallet_positions(w):
    """tokens que a wallet segura hoje (>= US$20); se não segura nada, os tokens que negociou (ligação fraca)"""
    tr={p['token_address']:p for p in w['positions']}
    hold=[h for h in HOLD.get(w['address'].lower(),[]) if ok_token(h['token'],True)]
    trad=[h for h in TRADED.get(w['address'].lower(),[]) if ok_token(h['token'],False)]
    if hold or trad:
        out=[]
        for h in trad:
            p=tr.get(h['token'])
            hl=h['hours_after_launch'] if h['hours_after_launch'] is not None else (p['hours_after_launch'] if p else 999)
            if dead(h['token']): continue
            out.append(dict(token_address=h['token'],value=0,held=False,first=h['first_in_ts'] or h['last_ts'],last=h['last_ts'],hl=hl,mult=p['multiple'] if p else None))
        for h in hold:
            p=tr.get(h['token'])
            hl=h['hours_after_launch'] if h['hours_after_launch'] is not None else (p['hours_after_launch'] if p else 999)
            out.append(dict(token_address=h['token'],value=h['value_usd'],held=True,first=h['first_in_ts'] or (p['first_buy_ts'] if p else NOW),
                            hl=hl,mult=p['multiple'] if p else None))
        for x in out: x['rv']=round(relevance(x),3)
        out.sort(key=lambda x:-x['rv'])   # mais relevantes primeiro (saldo atual pesa mais)
        return out[:30]
    out=[dict(token_address=p['token_address'],value=0,held=False,first=p['first_buy_ts'],hl=p['hours_after_launch'],mult=p['multiple'])
            for p in w['positions'] if ok_token(p['token_address'],False)]
    for x in out: x['rv']=round(relevance(x),3)
    return sorted(out,key=lambda x:-x['rv'])[:30]
CAB=json.load(open(DATA+'/nexora_cabals.json'))['groups']
N_CABAL=sum(g['size'] for g in CAB)
# relógio do build = hora do snapshot (build reproduzível: refazer o site não muda dados nem 'há X horas')
NOW=float(os.environ.get('NEXORA_NOW') or SNAP or time.time())
NETL={'elysium':'ELYSIUM','robinhood':'ROBINHOOD','base':'BASE','eth':'ETHEREUM'}
chains=sorted({w['chain'] for w in main},key=lambda c:(c!='elysium',c))
CHAIN_LABEL='EVM ('+', '.join(NETL.get(c,c.upper()).title() for c in chains)+')'
clamp=lambda x,a,b:max(a,min(b,x))
short=lambda a:'0x'+a[2:6].upper()+'...'+a[-4:].upper()
def ago(ts):
    m=int(max(0,NOW-ts)/60)
    if m<60: return f"{m}M AGO"
    h=m//60
    if h<24: return f"{h}H {m%60:02d}M"
    return f"{h//24}D {h%24:02d}H"
def ring_layout(n,rx_max=430,ry_max=236):
    """posições em anéis elípticos dentro de 1000x560 (centro 500,280)"""
    if n<=0: return []
    caps=[1];
    while sum(caps)<n: caps.append(6*len(caps)+ (len(caps)>2)*len(caps)*2)
    k=len(caps)-1; out=[]
    for ri,cap in enumerate(caps):
        m=min(cap,n-len(out))
        if m<=0: break
        f=ri/max(1,k); rx,ry=rx_max*f,ry_max*f
        for j in range(m):
            a=-math.pi/2+ri*0.45+2*math.pi*j/max(1,m)
            out.append((round(500+rx*math.cos(a)),round(280+ry*math.sin(a))))
    return out
# ---- tokens: todos os que aparecem nas posições das 50 wallets
order=[]
POS={w['address']:wallet_positions(w) for w in main}
for w in main:
    for p in POS[w['address']]:
        if p['token_address'] not in order: order.append(p['token_address'])
tid={a:f"t{i+1}" for i,a in enumerate(order)}
# ---- wallets
P=[w['points'] for w in main]; lo,hi=math.log(min(P)),math.log(max(P))
score=lambda p:round(61+35*(math.log(p)-lo)/max(1e-9,(hi-lo)),1)
pos=ring_layout(len(main))
ee=[];ne=[]
for i,w in enumerate(main):
    s_=score(w['points'])
    tot_b=sum(p['bought_usd'] for p in w['positions'])
    tot_h=sum(p['holding_usd'] for p in w['positions']); tot_r=sum(p['realized_usd'] for p in w['positions'])
    pnl=max(1,round(tot_r+tot_h-tot_b))
    c=round(clamp(0.3+0.13*math.log10(max(tot_b,10)),0.35,0.95),2)
    fdv=w['entry_fdv_usd'];risk='HIGH' if fdv<300_000 else 'MEDIUM' if fdv<2_000_000 else 'LOW'
    x,y=pos[i]
    ee.append(dict(id=f"w{i+1}",a=short(w['address']),full=w['address'],s=s_,c=c,win=round(w['best_multiple'],1),pnl=pnl,ae=fdv,risk=risk,
        early=sum(1 for p in w['positions'] if p['hours_after_launch']<=6),age=f"{w['tx_count']:,} TRADES",cat="MEMES · "+NETL.get(w['chain'],w['chain'].upper()),net=w['chain'],x=x,y=y))
    PS=POS[w['address']]; totv=sum(p['value'] for p in PS)
    for p in PS:
        al=round(100*p['value']/totv,1) if totv>0 else 0.0
        rc=1.0 if p['held'] else 0.15
        d=-round((NOW-p['first'])/86400,1)
        ch=round((p['mult']-1)*100,1) if p['mult'] else round(TOK[p['token_address']].get('change_24h_pct',0),1)
        ne.append([f"w{i+1}",tid[p['token_address']],al,rc,d,ch,round(p['hl'],2),p['first'],i,p['value'],p['rv']])
# ---- tokens: score = soma ponderada do score das wallets que seguram (regra do projeto)
re_w=[.35,.2,.2,.15,.1]
te=[]
for a in order:
    L=[x for x in ne if x[1]==tid[a]]; T=TOK[a]
    held=[x for x in L if x[3]>0.5]
    q=sum(sorted([ee[x[8]]['s'] for x in L],reverse=True)[:3])/max(1,len(L[:3])); n=len(L)
    holdshare=len(held)/max(1,n)
    hrs=sorted(x[6] for x in L); sync=sum(1 for h in hrs if h<=hrs[0]+2)/max(1,n)
    liq=T['liquidity_usd']; px=T['price_usd']
    comp=[round(q,1),round(60+36*min(1,n/8),1),round(60+36*holdshare,1),round(60+36*sync,1),round(clamp(60+12*math.log10(max(liq,1e3)/1e4),55,96),1)]
    s_=round(sum(c*w for c,w in zip(comp,re_w)),1)
    sig='BULLISH' if holdshare>=0.6 else 'ACCUMULATING' if holdshare>=0.35 else 'DISTRIBUTING'
    sym='$'+(T['symbol'].upper() if T['symbol'].isascii() else T['symbol'])
    te.append(dict(id=tid[a],sym=sym,full=a,chain=T['chain'],s=s_,nw=0,net=round(sum(x[9] for x in L)),
        risk='HIGH' if liq<50_000 else 'MEDIUM' if liq<250_000 else 'LOW',liq=round(liq),sig=sig,c=round(min(.95,.4+.06*n),2),
        last="",lastTs=max(x[7] for x in L),cl=None,px=px,x=0,y=0,comp=comp))
tot=sum(t['s']*len([1 for x in ne if x[1]==t['id']]) for t in te) or 1
for t in te: t['nw']=round(t['s']*len([1 for x in ne if x[1]==t['id']])/tot,3)
te.sort(key=lambda t:-t['s'])
for t,(x,y) in zip(te,ring_layout(min(len(te),100))): t['x'],t['y']=x,y
for t in te[100:]: t['x'],t['y']=500,280
for t in te:
    lw=max([x for x in ne if x[1]==t['id']],key=lambda x:x[7]); t['last']=f"{ee[lw[8]]['a']} · {ago(lw[7])}"; del t['lastTs']
# ---- sinais reais: entradas mais recentes
SY={t['id']:t['sym'] for t in te}
ev=sorted(ne,key=lambda x:-x[7])[:6]
ge=[[ago(x[7]),"ENTRY",f"{ee[x[8]]['a']} entered {SY[x[1]]} {x[6]:.1f}H after launch · now {x[5]/100+1:.1f}x",f"w:{ee[x[8]]['id']}"] for x in ev]
ge.insert(0,["SCAN","SCORE",f"{ee[0]['a']} ranks #1 with a Nexora Score of {ee[0]['s']} · best trade {ee[0]['win']}x","w:w1"])
ge.insert(1,["SCAN","FILTER",f"{N_CABAL:,} wallets in coordinated groups were kept off this ranking",f"t:{te[0]['id']}"])
ge=ge[:8]
research = research_snapshot.load(DATA) if features.on('wallets_retrospectiva') else None
v3_meta = None
if research:
    ee, te, ne = research_snapshot.graph(research, ring_layout, short)
    ge = []
    CHAIN_LABEL = 'Robinhood Chain / Base'
    v3 = wallets_v3.load(DATA) if features.on('carteiras_v3') else None
    if v3:   # carteiras pontuadas da Robinhood + radar de tokens (no lugar da retrospectiva)
        ee, te, ne, v3_detail, v3_meta = wallets_v3.graph(v3, ring_layout, short)
        v3_meta['detail'], v3_size = wallets_v3.write_detail(v3_detail)
        v3_meta['devmap'], dv_n, v3_meta['dvc'] = wallets_v3.write_devmaps(te, DATA, features.on('mapa_dev'))
        if dv_n:
            v3_meta['dvm'] = wallets_v3.devmap_mandy()     # Mandy no mapa do dev: poses e falas gravadas (Fase AF)
            print(f"mapa_dev: carteira do dev de {dv_n} tokens e {len(v3_meta['dvc'])} casos reais")
        v3_meta['mf'] = mandy_files.write(DATA, bool(dv_n) and features.on('mandy_files'))  # MANDY FILES: dossiês dos casos fechados
        if features.on('top10_vivo'):   # TOP 10 AO VIVO (Fase AH): a lista do servidor (radar/top10.json via /api/activity)
            v3_meta['top10'] = 1
        if features.on('tokens_rejeitados'):   # TOKENS REJEITADOS (Fase AJ): tokens que saíram do top, com o motivo
            v3_meta['rejOn'] = 1
        if features.on('fase2') and features.on('top10_vivo'):   # FASE 2 (24/12/2026): tokens aceitos na fila do scan
            v3_meta['p2'] = 1
        if features.on('rotacao_carteiras'):   # rotação das carteiras do mapa: quem entrou e saiu na última leitura completa
            v3_meta['rot'] = wallets_v3.last_rotation(DATA)
        v3_meta['gate'].setdefault('rapidDrop', json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'risk-intelligence', 'policy.json')))['thresholds']['rapid_drop_15m_pct'])
        print(f"carteiras_v3: {len(ee)} carteiras, {len(te)} tokens, {len(ne)} ligações, posições {v3_size/1024:.0f} KB")
        CHAIN_LABEL = 'Robinhood Chain'
# Quote allowlist is generated from visible historical token contracts, not approval decisions.
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.abspath(OUT) == os.path.join(project_root, 'index.html'):
    with open(os.path.join(project_root, 'api', '_market_tokens.json'), 'w') as market_file:
        json.dump(wallets_v3.market_tokens(te) if v3_meta else
                  [{'chain': token['chain'], 'address': token['full'], **({'pool': token['pool']} if token.get('pool') else {})} for token in te
                   if research and token['chain'] in ('robinhood','base')], market_file, indent=2)
        market_file.write('\n')
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
def jsobj(d): return '{'+','.join(f'{k}:{J(v)}' for k,v in d.items())+'}'
ee_js='['+','.join(jsobj(e) for e in ee)+']'
te_js='['+','.join(jsobj(t) for t in te)+']'
ne_js=J([x[:7]+[x[10]] for x in ne])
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
    lambda m:f'const ee={ee_js},te={te_js},ne={ne_js}.map(([e,t,n,a,s,i,h,v])=>({{w:e,t:t,al:n,rc:a,d:s,ch:i,hl:h,rv:v}}))',regex=True)
rep(r'ie=\{w1:[^}]*\}',lambda m:'ie={}',regex=True)
rep(r'ge=\[\["2M AGO".*?"t:orbit"\]\]',lambda m:'ge='+ge_js,regex=True)
rep(r'const _e=\{w1:\[.*?\};',lambda m:'const _e='+pos_js+';',regex=True)
# sizes for many nodes
rep('("w"===t?34+1.9*(e.d.s-74):30+1.6*(e.d.s-65))','("w"===t?(ee.length>12?12+.6*(e.d.s-60):34+1.9*(e.d.s-74)):(te.length>12?10+.45*(e.d.s-60):30+1.6*(e.d.s-65)))')
rep('N("text",{class:"sym","font-size":Math.max(12,.38*n)},a)','N("text",{class:"sym","font-size":Math.max(te.length>12?7:12,.38*n)},a)')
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
rep(r'Example: <strong>\$FUSE</strong>.*?ranks last at \$\{se\.fuse\.s\}\.',lambda m:'Wallets in coordinated groups (bundles and sybil farms) are kept off this ranking.',regex=True)
# honesty texts
rep('Everything here is fictional demo data, marked DEMO DATA on every panel. No real wallets, prices or partners.','Wallets here are real '+CHAIN_LABEL+' addresses from the Nexora scan of public DEX trades. Scores, PnL and risk are estimates, and this is a static snapshot, not live data yet.')
rep('This preview runs on fictional demo data, so it is not reading a live chain yet. Everything you see shows how the analysis will look.','This preview shows a static snapshot of real '+CHAIN_LABEL+' wallets. It is not reading the chain live yet.')
rep('All figures are fictional demo data.','Real '+CHAIN_LABEL+' wallets · metrics are estimates from a static snapshot.')
rep('DEMO DATA','SNAPSHOT DATA','all')
rep('<td class="n">+${((e.s-74)/28).toFixed(2)}</td>','<td class="n">+${e.c.toFixed(2)}</td>')
rep('pe=e=>"$"+(e<.01?e.toFixed(5)','pe=e=>"$"+(e<1e-4?e.toPrecision(3):e<.01?e.toFixed(5)')
rep('<td class="n">${J(o)}</td><td><span class="pill ${i}">${s}</span></td>','<td class="n">${J(e.ch)}</td><td><span class="pill ${i}">${s}</span></td>')
import mandy_links
s=mandy_links.apply(s)
import galaxy
s=galaxy.apply(s)
import mandy_voice
s=mandy_voice.apply(s)
import radio
s=radio.apply(s)
import band
if features.on('banda'): s=band.apply(s)  # a banda dos filmes: a estação JAZZ LOUNGE e a música do MANDY FILES (25/12/2026)
import perf
s=perf.apply(s)
import polish
s=polish.apply(s)
print('features:', features.summary())
import galaxy_style
if features.on('bolhas_novas'): s=galaxy_style.apply(s)  # novo visual das bolhas da página inicial (Fase D7), no estilo do mapa do terminal
import mandy_video
s=mandy_video.apply(s)  # Mandy em vídeo (só age se houver data/mandy_loops.json)
import mandy_chat
s=mandy_chat.apply(s)  # respostas padrão (conversa casual, teste de voz), gravadas nas duas vozes
import mandy_ai
mandy_ai.export(ee,te,ne,research=research)  # dados compactos para o cérebro da Mandy no servidor (api/_mandy_data.json)
s=mandy_ai.apply(s)  # Mandy conversa: motor local primeiro, IA (/api/mandy) só no que ele não entender
import mandy_map
if features.on('mapa_terminal'): s=mandy_map.apply(s)  # mapa de bolhas dentro do terminal da Mandy (o mapa acompanha a conversa)
import trade
if features.on('trade'): s=trade.apply(s)  # botão TRADE nos tokens: copia o contrato e abre o Altcoinist / BasedBot no Telegram (Fase D8)
import fomo
if features.on('fomo'): s=fomo.apply(s)  # 4º item do menu: a página da Mandy no FOMO, onde saem os sinais (Fase D8)
import radio_fm
if features.on('radio_fm'): s=radio_fm.apply(s)  # NEXORA FM: o estúdio da rádio com a Mandy de locutora, aberto pelo menu de estações (Fase D9)
import wallet_identity
if features.on('identidade_wallets'): s=wallet_identity.apply(s,ee,te,ne,OUT)  # identidade global das carteiras + FOMO (etiquetas, perfis, convergência)
elif wallet_identity.DEMO: raise SystemExit("NEXORA_IDENTITY_DEMO=1 precisa da chave 'identidade_wallets' (NEXORA_ON=identidade_wallets)")
import mandy_secret
s=mandy_secret.apply(s)  # sigilo da metodologia (regra do dono, sempre ligada; substituiu o score_secret/pontuacao_secreta): a Mandy nunca explica como a nota é calculada
import i18n_site
s=i18n_site.apply(s)  # idiomas: seletor no topo, tradução e voz por idioma (Fase N)
import lang_portal
if features.on('idioma_portal'): s=lang_portal.apply(s)  # troca de idioma com a animação Portal (Fase P)
import limits
s=limits.apply(s)  # limite provisório: 100 perguntas/hora, contador zerado
import bgstage
if features.on('fundo_palco'): s=bgstage.apply(s)  # fundo PALCO escolhido no editor de fundos (Fase O; só age se houver data/site_bg.json)
import bubble_skin
if features.on('bolhas_vidro'):  # bolhas de vidro do Bubble Lab (Fase R); conflita com a D7
    if features.on('bolhas_novas'): raise SystemExit("features: 'bolhas_vidro' precisa da 'bolhas_novas' desligada")
    s=bubble_skin.apply(s)
import token_bar
if v3_meta and v3_meta.get('mf'): s=mandy_files.menu(s)  # 03 MANDY FILES (antes do ROADMAP, que usa o próximo item livre)
if features.on('faixa_token'): s=token_bar.apply(s)  # faixa do token (X, Pons, CA) embaixo do logo e item ROADMAP no menu (Fase S)
import roadmap
if features.on('roadmap_mandy'): s=roadmap.apply(s)  # ROADMAP: visita guiada com a Mandy pelas telas reais (terminal de tela cheia + painel)
# V3 RESEARCH / WATCHLIST: fora do menu e fora do site por pedido do dono (13/12/2026: "tira esse v3 watchlist").
# A página research-v3.html continua no repositório, mas não é publicada (.assetsignore / .vercelignore).
if research:
    s = research_snapshot.apply(s, research, v3_meta)
import galaxy_physics
if features.on('fisica_bolhas'): s=galaxy_physics.apply(s)  # física e espaçamento das bolhas, roda do mouse dá zoom (19/12/2026)
import map_canvas
# o mapa de bolhas pintado num canvas: bolhas e nomes desenhados uma vez, só o que está à vista em cada quadro (26/12/2026)
if features.on('mapa_canvas') and not features.on('identidade_wallets'): s=map_canvas.apply(s)
import intro_beta
if features.on('intro_beta'): s=intro_beta.apply(s)  # tela inicial: só o nome NEXORA e um START pequeno (16 e 26/12/2026)
import opening
if features.on('intro_beta') and features.on('abertura_site'): s=opening.apply(s)  # quatro filmes de abertura, um por visita (26/12/2026)
import intro_min
if features.on('intro_beta') and features.on('abertura_minima') and not features.on('abertura_site'): s=intro_min.apply(s)  # a entrada minimalista (26/12/2026)
import wallet_icon
if features.on('wallet_icon'): s=wallet_icon.apply(s)  # conexão RainbowKit (o PREMIUM lê o saldo da carteira conectada)
import mandy_backend
s = mandy_backend.apply(s)
import scan_queue
if features.on('scan_real'):  # FILA DO SCAN: análise real do token / carteira colado no terminal, um por vez (Fase AG)
    s=scan_queue.apply(s)
    import scan_data; scan_data.main()  # api/_scan_data.json: os números do radar (filtro, dev, carteiras) para o servidor
    if features.on('fila_tvs'): s=scan_queue.apply_tvs(s)  # a fila ao vivo nas TVs laterais (computador) e numa faixa (celular)
    if features.on('fila_terminal'): s=scan_queue.apply_term(s)  # a fila no terminal da Mandy + falas prontas para gravar
import premium
premium.write_server(features.on('premium'))  # api/_premium.json: o servidor da fila confere o saldo só com a chave ligada
if features.on('premium'): s=premium.apply(s)  # PREMIUM: 250 mil $NEXORA para digitar no terminal, abrir os mapas do dev e usar a fila
import audio_wake
if features.on('audio_volta'): s=audio_wake.apply(s)  # o som volta depois de sair do site (o iPhone deixava o som "interrupted")
import perf_pc
if features.on('computador_leve'): s=perf_pc.apply(s)  # telas de carregamento escondidas e animações infinitas a ~15 qps (21/12/2026)
import analytics
if features.on('analytics'): s=analytics.apply(s)  # Vercel Web Analytics: visitas e pessoas diferentes (20/12/2026)
import fresh
if features.on('pagina_nova'): s=fresh.apply(s)  # a aba aberta antes de uma publicação percebe e se atualiza (24/12/2026)
if v3_meta and v3_meta.get('mf'): s=mandy_files.head(s)  # quem chega por /mandyfiles não vê o logo do site antes
import paths
s=paths.apply(s)  # /assets/… a partir da raiz: o site também abre em /mandyfiles e /mandyfiles/001 (24/12/2026)
open(OUT,'w').write(s)
print('ok wallets',len(ee),'tokens',len(te),[ (t['sym'],t['s'],t['sig']) for t in te][:10])
if ee:
    print('scores',ee[0]['s'],ee[-1]['s'])
