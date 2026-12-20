"""NEXORA CABALS (Fase F do CLAUDE.md): página de cabalas em modo detetive.

- Menu lateral: o 3º item (antes "LOCKED") vira "03 CABALS". O clique abre uma tela de carregamento no estilo da troca
  de idioma e o site inteiro vira a NEXORA CABALS (estética violeta e dourada do filme Cabals), como o terminal da Mandy.
- Casos: os grupos de data/nexora_cabals.json. Evidências reais da blockchain (data/nexora_cabal_evidence.json, gerado por
  scripts/pipeline/cabal_evidence.py): quando cada carteira entrou e saiu de cada token, de quem recebeu, quanto comprou
  e as transferências entre carteiras do mesmo grupo.
- Quadro do caso: uma trilha por token (tempo após o lançamento, escala log), as carteiras nas mesmas linhas em todas
  as trilhas, janela sincronizada em dourado, pistas calculadas no build e o registro de cada carteira com links.
- O usuário dá o veredito (suspeito, inconclusivo, liberado), marca carteiras e anota; tudo fica no navegador (nx_cab).
- Os dados vão num arquivo à parte (assets/cabals.<hash>.json), baixado só ao abrir a NEXORA CABALS.
- Inglês e português no próprio módulo (redesenha ao trocar de idioma).
- Com a NEXORA CABALS aberta, as animações do site principal (poeira, painéis laterais e galáxia) ficam paradas.
- O dourado é --cbg (não --g): a NEXORA FM registra --g como <color> (@property) para o site todo e "rgba(var(--g),.1)"
  deixava de valer (de 12 a 13/12/2026 a faixa da janela sincronizada saía preta e os dourados sumiam).
Aplicado pelo scripts/build_site.py. Idempotente.
"""
import collections, glob, hashlib, json, math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '/*nx-cabals*/'
TYPE = {'synchronized-entry': 'sync', 'same-pattern': 'same', 'multi-token': 'multi', 'single-token-bundle': 'bundle'}
SKIP = {'WHYPE', 'HYPE', 'KNTQ', 'MONTRA', 'UBTC', 'UETH', 'USOL', 'WETH', 'WBTC'}
MAX_LANES = 6


def _stable(sym):
    s = sym.upper()
    return 'USD' in s or s in {'DAI', 'USDT0', 'USD₮0', 'FEUSD'}


def tight(ts, k):
    """menor janela que contém k horários (ts ordenado): (largura, i)"""
    best = None
    for i in range(len(ts) - k + 1):
        w = ts[i + k - 1] - ts[i]
        if best is None or w < best[0]:
            best = (w, i)
    return best


BAD = re.compile(r'f+a+g+(o+t|s)?|n+i+g+(g+a|g+e+r|a)|r+e+t+a+r+d|k+i+k+e|c+u+n+t|tr+a+n+n+y', re.I)


def _sym(t, TK):
    s = (TK.get(t, {}).get('sym') or '?').lstrip('$').strip() or '?'
    return '\u2588' * min(len(s), 6) if BAD.search(s) else s


W = dict(sync=1.0, block=1.25, size=.8, exit=.9, recur=.75, link=1.6)


def score(clues, n):
    """suspeita 0-100: melhor pista de cada tipo (peso por tipo) + reforço por tipos diferentes e por cobertura"""
    best = {}
    for c in clues:
        cov = min(1, len(c[3]) / max(2, n))
        v = c[1] * W[c[0]] * (.55 + .45 * cov)
        best[c[0]] = max(best.get(c[0], 0), v)
    raw = sum(best.values()) + .35 * max(0, len(best) - 1)
    return max(5, min(99, round(100 * (1 - math.exp(-raw / 6)))))


# redes na ordem do projeto (Robinhood primeiro): código curto, grupos, evidências
CHAINS = [('hood', 'nexora_cabals_robinhood.json', 'nexora_cabal_evidence_robinhood.json'),
          ('base', 'nexora_cabals_base.json', 'nexora_cabal_evidence_base.json'),
          ('ely', 'nexora_cabals.json', 'nexora_cabal_evidence.json')]


def build_pack(data_dir):
    T, TI, C, meta = [], {}, [], {}
    for code, gf, ef in CHAINS:
        gp, evp = os.path.join(data_dir, gf), os.path.join(data_dir, ef)
        if not os.path.exists(gp):
            continue
        G = json.load(open(gp))
        EV = json.load(open(evp)) if os.path.exists(evp) else dict(tokens={}, wallets={}, edges=[], generated_at=0)
        cs = _cases(G['groups'], EV, code, T, TI)
        meta[code] = dict(snap=G.get('generated_at', ''), ev=EV.get('generated_at', 0), n=len(cs))
        C += cs
    return dict(v=2, ch=meta, T=T, C=C)


def _cases(groups, EV, code, T, TI):
    TK, WL = EV['tokens'], EV['wallets']
    NW = max(1, len(WL))
    # contraparte que manda o token para 3+ membros diferentes = pool/roteador
    recv = collections.defaultdict(set)
    for w, d in WL.items():
        for t, r in d.items():
            recv[(t, r['fi'][4])].add(w)
    pool = {k for k, v in recv.items() if len(v) >= 3}
    # tokens de fundo: presentes em muitos grupos ou em muitas carteiras (airdrop/spam, moedas da rede)
    gfreq = collections.Counter()
    for g in groups:
        gfreq.update({t for m in g['members'] for t in WL.get(m['address'].lower(), {})})
    back = {t for t, n in gfreq.items() if n > len(groups) * .2 or TK.get(t, {}).get('members', 0) > NW * .12}
    # criação aproximada quando o mint não foi achado: a entrada mais antiga conhecida
    first = {}
    for w, d in WL.items():
        for t, r in d.items():
            first[t] = min(first.get(t, 1e12), r['fi'][0])

    def tix(t):
        k = code + ':' + t
        if k not in TI:
            v = TK.get(t, {})
            c = v.get('created_ts') or 0
            TI[k] = len(T)
            T.append([t, _sym(t, TK), int(c or v.get('pair_created') or first.get(t, 0)), 0 if c else 1, round(v.get('fdv') or 0),
                      round(v.get('liq') or 0), v.get('url') or ''])
        return TI[k]

    edges_by = collections.defaultdict(list)
    for e in EV['edges']:
        edges_by[e['f']].append(e)
    C = []
    for g in groups:
        mem = sorted(g['members'], key=lambda m: (not m['principal'], -m['points']))
        addrs = [m['address'].lower() for m in mem]
        mi = {a: i for i, a in enumerate(addrs)}
        # compras registradas pelo detector (trades públicos): reserva quando a coleta on-chain não achou a carteira
        pos = {}
        for a, m in zip(addrs, mem):
            for p in m.get('positions') or []:
                ta = (p.get('token_address') or '').lower()
                if ta and p.get('first_buy_ts') and (a not in WL or ta not in WL[a]):
                    pos[(a, ta)] = p
                    if ta not in TK:
                        TK[ta] = dict(sym=p.get('token') or '?', members=0, supply=0, fdv=p.get('entry_fdv_usd') or 0)
        cnt = collections.Counter(t for a in addrs for t in WL.get(a, {}))
        cnt.update(t for _, t in pos)
        # trilhas: tokens listados no grupo (endereço com mais membros para o símbolo), depois os que muitos membros
        # do grupo tocaram e que são raros fora dele (sem tokens de fundo)
        listed = [s.strip().lstrip('$') for s in g['token'].split(',') if s.strip()]
        lanes = []
        for s in listed:
            cands = [t for t in cnt if _sym(t, TK).upper() == s.upper()]
            if cands:
                t = max(cands, key=lambda t: (t not in back, cnt[t]))
                if t not in lanes:
                    lanes.append(t)
        lanes.sort(key=lambda t: -cnt[t])
        need = max(2, math.ceil(len(addrs) / 4))
        lift = lambda t: cnt[t] / len(addrs) / max(TK[t].get('members', 1) / NW, 1e-6)
        extra = sorted((t for t, n in cnt.items() if n >= need and t not in lanes and t in TK and t not in back
                        and not _stable(_sym(t, TK)) and _sym(t, TK).upper() not in SKIP and lift(t) >= 4),
                       key=lambda t: -cnt[t] * min(lift(t), 40))
        lanes = (lanes + extra)[:MAX_LANES]
        E = []
        for li, t in enumerate(lanes):
            sup = int(TK[t].get('supply') or 0)
            for a in addrs:
                r = WL.get(a, {}).get(t)
                if not r:
                    p = pos.get((a, t))
                    if p:  # sem transação: horário da 1ª compra vindo dos trades públicos
                        E.append([mi[a], li, int(p['first_buy_ts']), '', -4, 0, 0, 1, 0, -1])
                    continue
                fi = r['fi']
                src = fi[4].lower()
                s_ = -3 if int(src, 16) == 0 else mi[src] if src in mi else -1 if (t, src) in pool else -2
                szp = float(f'{int(fi[5]) / sup * 100:.3g}') if sup else 0
                xo = r.get('fo')
                E.append([mi[a], li, fi[0], fi[3][2:], s_, szp, xo[0] if xo else 0, r['ni'], r['no'], fi[1]])
        L = []
        for a in addrs:
            for e in edges_by.get(a, []):
                if e['t'] in mi:
                    L.append([mi[a], mi[e['t']], tix(e['tok']), e['ts'], e['tx'][2:]])
        # pistas
        clues = []
        for li, t in enumerate(lanes):
            le = sorted((x for x in E if x[1] == li), key=lambda x: x[2])
            if len(le) >= 2:
                k = max(2, math.ceil(len(le) / 2))
                w, i0 = tight([x[2] for x in le], k)
                st = 3 if w <= 2 else 2 if w <= 30 else 1 if w <= 600 else 0
                if st:
                    clues.append(['sync', st, li, [x[0] for x in le[i0:i0 + k]], w, k])
                byb = collections.defaultdict(list)
                for x in le:
                    if x[9] >= 0:
                        byb[x[9]].append(x[0])
                bb = max(byb.values(), key=len) if byb else []
                if len(bb) >= 2:
                    clues.append(['block', 3 if len(bb) >= 3 else 2, li, bb, len(bb), 0])
                # tamanho: só compras de verdade (vindas de pool ou de outra carteira, não poeira)
                sz = sorted((x[5], x[0]) for x in le if x[5] >= .001 and x[4] != -3)
                best, bv = [], 0
                for v, _ in sz:
                    grp = [m for u, m in sz if abs(u - v) <= .02 * v]
                    if len(grp) > len(best):
                        best, bv = grp, v
                if len(best) >= 3:
                    clues.append(['size', 3 if len(best) >= 5 else 2, li, best, bv, 0])
                xs = sorted((x[6], x[0]) for x in le if x[6])
                if len(xs) >= 3:
                    k = max(3, math.ceil(len(xs) / 2))
                    w, i0 = tight([v for v, _ in xs], k)
                    st = 3 if w <= 60 else 2 if w <= 600 else 1 if w <= 3600 else 0
                    if st:
                        clues.append(['exit', st, li, [m for _, m in xs[i0:i0 + k]], w, k])
        if len(lanes) >= 2:
            per = collections.Counter(x[0] for x in E)
            rec = [m for m, n in per.items() if n >= 2]
            if len(rec) >= 2:
                top = max(per.values())
                clues.append(['recur', 3 if len(rec) >= max(3, len(addrs) / 2) else 2, -1, sorted(rec), len(rec), top])
        if L:
            clues.append(['link', 3 if len(L) >= 3 else 2, -1, sorted({x[0] for x in L} | {x[1] for x in L}), len(L), 0])
        clues.sort(key=lambda c: (-c[1] * W[c[0]], -len(c[3])))
        C.append(dict(id=g.get('group_id') or g['principal'].get('cabal_id'), ch=code, ty=[TYPE.get(x.strip(), x.strip()) for x in g['type'].split('+')],
                      tk=', '.join(listed), n=g['size'], b=g['total_bought_usd'], r=g['total_realized_usd'], h=g['total_holding_usd'],
                      mm=g['median_multiple'], m=[[a[2:], m['points'], 1 if m['principal'] else 0] for a, m in zip(addrs, mem)],
                      L=[tix(t) for t in lanes], e=[x[:9] for x in E], l=L, c=clues, sc=score(clues, len(addrs)) if E else 0,
                      # cases of scripts/radar/cabal_cases.py: wallets the V3 map left out for the cabal rule (dx = how many)
                      **({'v3': 1, 'dx': len(g.get('offMap') or [])} if g.get('v3') else {})))
    return C


def write_pack(pack):
    out = os.path.join(ROOT, 'assets')
    raw = json.dumps(pack, ensure_ascii=False, separators=(',', ':')).encode()
    name = f'cabals.{hashlib.sha1(raw).hexdigest()[:8]}.json'
    for old in glob.glob(os.path.join(out, 'cabals.*.json')):
        if os.path.basename(old) != name:
            os.remove(old)
    with open(os.path.join(out, name), 'wb') as f:
        f.write(raw)
    return f'assets/{name}', len(raw)


CSS = MARK + r'''.mi.nxcab{color:rgba(222,212,255,.86)}.mi.nxcab .nw{margin-left:12px;font:400 9.5px/1 var(--f2);letter-spacing:.18em;color:#f3dca8;border:1px solid rgba(240,200,120,.5);padding:4px 6px 3px;border-radius:9px;background:rgba(240,200,120,.08)}
.mi.nxcab:hover,.mi.nxcab.kf{color:#fff;background:linear-gradient(90deg,rgba(150,122,255,.22),transparent)}
.cab-on #app,.cab-on #crt,.cab-on #hud,.cab-on #plinth,.cab-on #mandy,.cab-on footer.ver,.cab-on #scene,.cab-on #dust,.cab-on #vig,.cab-on #grade,.cab-on #intro{visibility:hidden}.cab-on #mtog,.cab-on #replay{display:none}html.cab-on,.cab-on body{overflow:hidden}
.cab-on .tbtn{border-color:rgba(190,172,255,.45);background:rgba(10,8,22,.78)}.cab-on .tbtn:hover,.cab-on .tbtn:focus-visible{border-color:#e6defc;box-shadow:0 0 14px rgba(150,122,255,.55);background:rgba(40,28,90,.6)}
#nxcab{--v:150,122,255;--cbg:240,200,120;--ink:#efeaf9;--dm:#8e88a8;--cbl:clamp(268px,21vw,340px);--cbr:clamp(300px,25vw,410px);position:fixed;inset:0;z-index:55;display:none;grid-template-columns:var(--cbl) minmax(0,1fr);color:var(--ink);background:#06050b;font:300 13px/1.5 var(--f2);letter-spacing:.01em;opacity:0;transition:opacity .35s}
.cab-on #nxcab{display:grid}#nxcab.in{opacity:1}
#nxcab::before{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(1100px 680px at 74% 18%,rgba(70,46,150,.34),transparent 62%),radial-gradient(800px 560px at 6% 96%,rgba(46,30,96,.4),transparent 62%),linear-gradient(rgba(170,150,255,.045) 1px,transparent 1px) 0 28px/64px 64px,linear-gradient(90deg,rgba(170,150,255,.045) 1px,transparent 1px) 32px 0/64px 64px}
#nxcab::after{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 45%,transparent 55%,rgba(3,2,8,.7))}
#nxcab>*{position:relative;z-index:1}#nxcab button{cursor:pointer}#nxcab a{color:inherit}
.cb-side{display:flex;flex-direction:column;min-height:0;padding:22px 14px 14px 2.2vw;border-right:1px solid rgba(180,160,255,.12);background:linear-gradient(90deg,rgba(10,8,22,.55),rgba(10,8,22,0))}
.cb-logo b{display:block;font:700 clamp(34px,3.3vw,56px)/.9 var(--f1);letter-spacing:.08em;background:linear-gradient(180deg,#fff 0,#e3dcfa 38%,#8a7fb0 52%,#efeaf9 62%,#a59ac6 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 12px rgba(150,122,255,.45))}
.cb-logo i{display:block;margin-top:6px;font:500 clamp(18px,1.6vw,26px)/1 var(--f1);font-style:normal;letter-spacing:.62em;background:linear-gradient(180deg,#fff6de,#f2cf86 55%,#b98f45);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 10px rgba(240,200,120,.35))}
.cb-logo .sub{display:block;margin-top:10px;font:400 10px/1.4 var(--f2);letter-spacing:.3em;color:rgba(214,206,240,.62)}
.cb-logo .sub::after{content:"";display:block;width:56px;height:1px;margin-top:12px;background:linear-gradient(90deg,#f2cf86,transparent)}
.cb-back{margin-top:16px;align-self:flex-start;height:34px;padding:0 14px;border:1px solid rgba(190,172,255,.42);background:rgba(20,14,44,.6);color:#e6defc;font:500 13px/1 var(--f1);letter-spacing:.2em;transition:border-color .2s,box-shadow .2s}
.cb-back:hover,.cb-back:focus-visible{border-color:#e6defc;box-shadow:0 0 14px rgba(var(--v),.5);outline:0}
.cb-prog{margin-top:16px;font:400 10px/1 var(--f2);letter-spacing:.24em;color:var(--dm)}.cb-prog i{display:block;height:2px;margin-top:8px;background:rgba(var(--v),.18)}.cb-prog b{display:block;height:100%;width:0;background:linear-gradient(90deg,#9c86ff,#f2cf86);transition:width .5s}
.cb-hd{display:flex;justify-content:space-between;align-items:baseline;margin:18px 0 8px;font:500 14px/1 var(--f1);letter-spacing:.3em;color:#d9d1f7}.cb-hd .cnt{font:400 10px var(--f2);letter-spacing:.16em;color:var(--dm)}
.cb-q{width:100%;height:34px;padding:0 10px;border:1px solid rgba(180,160,255,.25);background:rgba(8,6,18,.7);color:var(--ink);font:400 12px var(--f2);letter-spacing:.04em;outline:0}.cb-q:focus{border-color:rgba(214,202,255,.7);box-shadow:0 0 12px rgba(var(--v),.3)}
.cb-chn{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;margin:12px 0 4px}.cb-chn button{display:flex;align-items:center;gap:7px;height:30px;padding:0 9px;border:1px solid rgba(180,160,255,.22);background:rgba(16,12,32,.5);color:var(--dm);font:500 11.5px/1 var(--f1);letter-spacing:.16em;text-align:left;transition:color .2s,border-color .2s,background .2s}.cb-chn button small{margin-left:auto;font:400 9.5px/1 var(--f2);letter-spacing:.08em;opacity:.8}.cb-chn button i,.cb-pill.ch i{width:7px;height:7px;border-radius:50%;flex:none;background:#cdb8ff;box-shadow:0 0 8px currentColor}.cb-chn .hood i,.cb-pill.ch.hood i{background:#c6f46a;color:#c6f46a}.cb-chn .base i,.cb-pill.ch.base i{background:#5b8cff;color:#5b8cff}.cb-chn .ely i,.cb-pill.ch.ely i{background:#a58bff;color:#a58bff}.cb-chn .all i{background:linear-gradient(90deg,#c6f46a,#5b8cff,#a58bff);color:#a58bff}.cb-chn button[aria-pressed=true]{color:#fff;border-color:rgba(214,202,255,.7);background:rgba(var(--v),.2)}.cb-chn button:hover{color:#fff;border-color:rgba(214,202,255,.55)}.cb-pill.ch{display:inline-flex;align-items:center;gap:7px;border-color:rgba(var(--cbg),.55);color:#f6e3b8}.cb-case .chb{font-style:normal;margin-right:7px;padding:1px 4px;border:1px solid currentColor;font-size:8.5px;letter-spacing:.12em}.cb-case .chb.v3{color:#ffb37a;border-color:rgba(255,179,122,.7)}.cb-pill.v3{color:#ffd2ad;border-color:rgba(255,179,122,.6);background:rgba(255,140,80,.1)}.cb-case .chb.hood{color:#c6f46a}.cb-case .chb.base{color:#7ea6ff}.cb-case .chb.ely{color:#b9a6ff}
.cb-flt{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}.cb-flt button,.cb-tla button,.cb-tabs button{height:26px;padding:0 9px;border:1px solid rgba(180,160,255,.22);background:transparent;color:var(--dm);font:400 10px/1 var(--f2);letter-spacing:.14em;transition:color .2s,border-color .2s,background .2s}
.cb-flt button[aria-pressed=true],.cb-tla button[aria-pressed=true],.cb-tabs button[aria-selected=true]{color:#fff;border-color:rgba(214,202,255,.7);background:rgba(var(--v),.18)}
.cb-flt button:hover,.cb-tla button:hover,.cb-tabs button:hover{color:#fff;border-color:rgba(214,202,255,.55)}
.cb-list{flex:1;min-height:0;overflow:auto;margin:2px -6px 0 0;padding-right:6px;scrollbar-width:thin;scrollbar-color:rgba(150,122,255,.4) transparent}
.cb-case{display:grid;grid-template-columns:1fr auto;gap:2px 8px;width:100%;margin:0 0 4px;padding:9px 10px 8px;border:1px solid rgba(180,160,255,.12);border-left:2px solid transparent;background:rgba(16,12,32,.55);color:var(--ink);text-align:left;transition:border-color .2s,background .2s}
.cb-case:hover,.cb-case:focus-visible{border-color:rgba(214,202,255,.45);background:rgba(30,22,62,.6);outline:0}.cb-case.on{border-color:rgba(214,202,255,.6);border-left-color:#f2cf86;background:linear-gradient(90deg,rgba(var(--v),.22),rgba(16,12,32,.6))}
.cb-case .id{font:500 15px/1 var(--f1);letter-spacing:.14em}.cb-case .vd{justify-self:end;font:400 9px/1 var(--f2);letter-spacing:.16em;padding:3px 6px;border:1px solid currentColor;color:var(--dm)}
.cb-case .vd.suspect{color:#ff9d8a}.cb-case .vd.unsure{color:#f2cf86}.cb-case .vd.cleared{color:#9fe0b8}.cb-case .vd.open{opacity:.55}
.cb-case .tk{grid-column:1/-1;font:400 11px/1.3 var(--f2);color:#cfc5f2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.cb-case .mt{font:400 9.5px/1.45 var(--f2);letter-spacing:.14em;color:var(--dm)}
.cb-case .su{align-self:center;width:54px;height:3px;background:rgba(var(--v),.18)}.cb-case .su i{display:block;height:100%;background:linear-gradient(90deg,#9c86ff,#f2cf86)}
.cb-foot{margin:10px 0 0;font:400 9.5px/1.5 var(--f2);letter-spacing:.06em;color:rgba(160,152,190,.7)}
.cb-main{display:grid;grid-template-columns:minmax(0,1fr) var(--cbr);gap:14px;min-height:0;padding:76px 16px 16px 16px}
.cb-p{display:flex;flex-direction:column;min-height:0;border:1px solid rgba(180,160,255,.2);border-radius:10px;background:linear-gradient(180deg,rgba(20,16,38,.88),rgba(9,8,18,.93));box-shadow:inset 0 1px 0 rgba(210,198,255,.32),0 24px 60px -28px rgba(0,0,0,.85)}
.cb-board{padding:18px 20px 14px}.cb-bh{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px}
.cb-id{font:500 clamp(28px,2.4vw,40px)/1 var(--f1);letter-spacing:.1em;color:#f4f0ff}.cb-ty{display:flex;flex-wrap:wrap;gap:6px}
.cb-pill{display:inline-flex;align-items:center;height:24px;padding:0 10px;border:1px solid rgba(var(--v),.6);border-radius:12px;background:rgba(var(--v),.13);font:400 10px/1 var(--f2);letter-spacing:.16em;color:#e6defc;white-space:nowrap}
.cb-pill.gd{border-color:rgba(var(--cbg),.65);background:rgba(var(--cbg),.1);color:#f6e3b8}
.cb-sus{margin-left:auto;display:flex;align-items:center;gap:10px;font:400 10px/1 var(--f2);letter-spacing:.2em;color:var(--dm)}.cb-sus b{font:500 26px/1 var(--f1);letter-spacing:.04em;color:#f6e3b8}
.cb-sus i{width:96px;height:4px;background:rgba(var(--v),.18)}.cb-sus i u{display:block;height:100%;background:linear-gradient(90deg,#9c86ff,#f2cf86)}
.cb-stats{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:1px;margin:14px 0 12px;border:1px solid rgba(180,160,255,.12);background:rgba(180,160,255,.12)}
.cb-stats div{padding:9px 12px 8px;background:rgba(10,8,22,.92)}.cb-stats small{display:block;font:400 9px/1 var(--f2);letter-spacing:.2em;color:var(--dm)}.cb-stats b{display:block;margin-top:6px;font:500 19px/1 var(--f1);letter-spacing:.06em;color:#f1edff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.cb-stats div:last-child b{font:400 14px/19px var(--f2);letter-spacing:.03em;color:#f6e3b8}
.cb-tlh{display:flex;justify-content:space-between;align-items:center;gap:10px;font:400 10px/1.3 var(--f2);letter-spacing:.2em;color:#cbc3e6}.cb-tla{display:flex;gap:4px}
.cb-tlw{position:relative;flex:1;min-height:180px;display:flex;flex-direction:column;margin-top:8px}.cb-sx{position:absolute;top:84px;width:30px;height:64px;z-index:3;border:1px solid rgba(214,202,255,.45);background:rgba(16,12,34,.92);color:#efeaff;font:400 22px/1 var(--f1);box-shadow:0 10px 30px -8px rgba(0,0,0,.8)}.cb-sx.l{left:134px}.cb-sx.r{right:4px}.cb-sx:hover{border-color:#fff;box-shadow:0 0 16px rgba(150,122,255,.6)}.cb-sx[hidden]{display:none}
.cb-tl{flex:1;min-height:180px;overflow:auto;border-top:1px solid rgba(180,160,255,.1);scrollbar-width:thin;scrollbar-color:rgba(150,122,255,.4) transparent;overscroll-behavior:contain}
.cb-tl svg{display:block;font-family:var(--f2)}.cb-tl .lab{font:400 11px var(--f2);fill:#cfc6ee;letter-spacing:.04em}.cb-tl .lab.p{fill:#f6e3b8}.cb-tl .lab small{font-size:9px}
.cb-tl .rowbg{fill:transparent}.cb-tl .row.z .rowbg{fill:rgba(180,160,255,.025)}.cb-tl .row:hover .rowbg,.cb-tl .row.sel .rowbg{fill:rgba(var(--v),.12)}.cb-tl .row.sel .rowbg{stroke:rgba(214,202,255,.5);stroke-width:1}
.cb-tl .row{cursor:pointer}.cb-tl .row:focus{outline:0}.cb-tl .row:focus-visible .rowbg{stroke:#fff}
.cb-tl .hd{position:sticky;top:0;z-index:3;display:flex;width:max-content;min-width:100%;background:linear-gradient(rgba(10,8,20,.97) 80%,rgba(10,8,20,.88))}.cb-tl .hd .c0{position:sticky;left:0;z-index:2;flex:none;display:flex;align-items:flex-end;padding:0 0 10px 8px;font:400 9px/1 var(--f2);letter-spacing:.16em;color:#6f6990;background:rgba(10,8,20,.97)}.cb-tl .hd svg{flex:none}.cb-tl .bw{display:flex;width:max-content;min-width:100%}.cb-tl .lb{position:sticky;left:0;z-index:2;flex:none;background:rgba(10,8,20,.94);box-shadow:inset -1px 0 0 rgba(180,160,255,.14),8px 0 14px -10px rgba(0,0,0,.9)}.cb-tl .bd{flex:none}.cb-tl .tick{stroke:rgba(210,200,255,.07)}.cb-tl .tick.t0{stroke:rgba(210,200,255,.22)}.cb-tl .tkl{font-size:9.5px;fill:#a7a0c4;text-anchor:middle;letter-spacing:.04em}.cb-tl .tkl0{font-size:9px;fill:#6f6990;letter-spacing:.16em}.cb-tl .tkm,.cb-tl .tk0{stroke:rgba(210,200,255,.45)}.cb-tl .brk{font-size:13px;fill:#8e88a8;text-anchor:middle}.cb-tl .brkl{stroke:rgba(210,200,255,.14);stroke-dasharray:1 5}.cb-tl .bandh{fill:rgba(var(--cbg),.55)}.cb-tl .lax{stroke:rgba(210,200,255,.3)}.cb-tl .lsep{stroke:rgba(180,160,255,.14)}
.cb-tl .lhd rect{fill:rgba(var(--v),.13);stroke:rgba(var(--v),.6)}.cb-tl .lhd text{font-size:11px;fill:#efeaff;letter-spacing:.12em}.cb-tl .lhd .n{fill:#8e88a8;font-size:10px;letter-spacing:.06em}
.cb-tl .band{fill:rgba(var(--cbg),.08);stroke:rgba(var(--cbg),.42);stroke-dasharray:3 4}.cb-tl .bandl{font-size:9.5px;fill:#f3dca8;letter-spacing:.12em}
.cb-tl .cn,.cb-tl .band,.cb-tl .tick,.cb-tl .brkl,.cb-tl .lsep,.cb-tl .pre{pointer-events:none}.cb-tl .cn{fill:none;stroke:rgba(var(--cbg),.38);stroke-width:1.1;stroke-dasharray:2 5}.cb-tl.nolinks .cn{display:none}
.cb-tl .d{transform-box:fill-box;transform-origin:center;animation:cbIn .45s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d,0ms)}
.cb-tl .d.b{stroke:#ff9d8a;stroke-width:1.6}.cb-tl .d.f{stroke:#9fe0b8;stroke-width:1.6}
@keyframes cbIn{0%{opacity:0;transform:scale(.2)}70%{opacity:1;transform:scale(1.25)}100%{opacity:1;transform:scale(1)}}
.cb-tl.hl .row:not(.on):not(.sel){opacity:.16}.cb-tl.hl .row.on .d{animation:cbPulse 1.6s ease-in-out infinite}@keyframes cbPulse{50%{filter:brightness(1.6) drop-shadow(0 0 6px rgba(240,200,120,.9))}}
.cb-tl .pre{font-size:8.5px;fill:#ff9d8a;letter-spacing:.1em}
.cb-empty{padding:40px 10px;text-align:center;color:var(--dm);font:400 12px/1.6 var(--f2);letter-spacing:.06em}
.cb-leg{display:flex;flex-wrap:wrap;gap:6px 16px;margin-top:10px;font:400 9.5px/1 var(--f2);letter-spacing:.14em;color:var(--dm)}.cb-leg span{display:inline-flex;align-items:center;gap:7px}
.cb-leg i{width:10px;height:10px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#f0eaff,#8c70ff 60%,#3c288c)}.cb-leg i.g{background:radial-gradient(circle at 35% 30%,#fff6de,#e8be6e 60%,#78561e)}
.cb-leg i.b{background:none;border:1.6px solid #ff9d8a}.cb-leg i.f{background:none;border:1.6px solid #9fe0b8}.cb-leg i.w{border-radius:0;width:14px;background:rgba(var(--cbg),.12);border:1px dashed rgba(var(--cbg),.6)}
.cb-ev{padding:14px 16px}.cb-tabs{display:flex;gap:4px}.cb-tabs button{flex:1;height:32px;font-size:10.5px}
.cb-tab{flex:1;min-height:0;overflow:auto;margin-top:12px;padding-right:4px;scrollbar-width:thin;scrollbar-color:rgba(150,122,255,.4) transparent}
.cb-read{padding:12px;border:1px solid rgba(var(--cbg),.35);background:rgba(var(--cbg),.05)}.cb-read small{display:block;font:400 9.5px/1 var(--f2);letter-spacing:.22em;color:#e9d6ab}
.cb-read b{display:block;margin-top:6px;font:500 30px/1 var(--f1);color:#f6e3b8;letter-spacing:.04em}.cb-read p{margin:6px 0 0;font:400 11px/1.5 var(--f2);color:#cfc5e8}
.cb-cl{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:6px}.cb-cl li{display:grid;grid-template-columns:auto 1fr auto;gap:10px;align-items:center;padding:10px;border:1px solid rgba(180,160,255,.16);background:rgba(14,10,30,.7)}
.cb-cl li.on{border-color:rgba(var(--cbg),.6);background:rgba(var(--cbg),.07)}.cb-cl .ic{width:8px;height:30px;background:rgba(var(--v),.5)}.cb-cl .s3 .ic{background:#f2cf86;box-shadow:0 0 10px rgba(240,200,120,.6)}.cb-cl .s2 .ic{background:#b9a6ff}
.cb-cl b{display:block;font:400 12px/1.45 var(--f2);color:#efeaff}.cb-cl small{display:block;margin-top:3px;font:400 9px/1 var(--f2);letter-spacing:.18em;color:var(--dm)}
.cb-cl button,.cb-act button,.cb-act a,.cb-rec a,.cb-vd button{height:26px;padding:0 9px;border:1px solid rgba(180,160,255,.3);background:rgba(20,14,44,.6);color:#e6defc;font:400 9.5px/24px var(--f2);letter-spacing:.14em;text-decoration:none;white-space:nowrap;display:inline-block}
.cb-cl button:hover,.cb-act button:hover,.cb-act a:hover,.cb-rec a:hover,.cb-vd button:hover{border-color:#e6defc;color:#fff}
.cb-note{margin:12px 0 0;font:400 10.5px/1.6 var(--f2);color:var(--dm)}
.cb-w h4{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px;margin:0;font:500 26px/1 var(--f1);letter-spacing:.08em;color:#f6e3b8}.cb-w h4 span{font:400 11px var(--f2);letter-spacing:.04em;color:#cfc5f2}
.cb-w .k{margin:6px 0 10px;font:400 9.5px/1.5 var(--f2);letter-spacing:.16em;color:var(--dm)}
.cb-rec{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 10px;margin-top:8px;padding:10px;border:1px solid rgba(180,160,255,.16);background:rgba(14,10,30,.7)}
.cb-rec .h{grid-column:1/-1;display:flex;justify-content:space-between;align-items:center}.cb-rec small{display:block;font:400 9px/1.2 var(--f2);letter-spacing:.16em;color:var(--dm)}.cb-rec b{display:block;margin-top:3px;font:500 18px/1 var(--f1);letter-spacing:.04em;color:#f1edff}
.cb-rec b.g{color:#f6e3b8}.cb-rec .none{grid-column:1/-1;color:var(--dm);font:400 10.5px var(--f2)}
.cb-lk{margin-top:10px;font:400 10.5px/1.6 var(--f2);color:#cfc5e8}.cb-lk div{display:flex;justify-content:space-between;gap:8px;padding:5px 0;border-bottom:1px solid rgba(180,160,255,.08)}
.cb-act{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}.cb-act .pin[aria-pressed=true]{border-color:#ff9d8a;color:#ffc2b6;background:rgba(255,120,100,.12)}
.cb-vd{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-top:8px}.cb-vd button{height:40px;font-size:10px}
.cb-vd button[aria-pressed=true].suspect{border-color:#ff9d8a;color:#ffd0c6;background:rgba(255,120,100,.14)}.cb-vd button[aria-pressed=true].unsure{border-color:#f2cf86;color:#fff0cf;background:rgba(240,200,120,.12)}.cb-vd button[aria-pressed=true].cleared{border-color:#9fe0b8;color:#d6ffe6;background:rgba(120,220,160,.1)}
.cb-ta{width:100%;min-height:120px;margin-top:8px;padding:10px;border:1px solid rgba(180,160,255,.25);background:rgba(8,6,18,.7);color:var(--ink);font:400 12px/1.55 var(--f2);resize:vertical;outline:0}.cb-ta:focus{border-color:rgba(214,202,255,.7)}
.cb-lbl{display:block;margin-top:16px;font:400 9.5px/1 var(--f2);letter-spacing:.22em;color:#d9d1f7}
.cb-pins{margin-top:8px;display:grid;gap:4px}.cb-pins button{display:flex;justify-content:space-between;width:100%;padding:7px 9px;border:1px solid rgba(255,157,138,.3);background:rgba(255,120,100,.06);color:#ffd8cf;font:400 11px var(--f2);text-align:left}
#nxcab>.cb-tip{position:fixed;z-index:6;pointer-events:none;min-width:180px;max-width:280px;padding:9px 11px;border:1px solid rgba(214,202,255,.45);background:rgba(10,8,22,.94);box-shadow:0 18px 40px -10px rgba(0,0,0,.8);font:400 11px/1.55 var(--f2);color:#e6defc;opacity:0;transform:translateY(4px);transition:opacity .12s,transform .12s}
#nxcab>.cb-tip.on{opacity:1;transform:none}.cb-tip b{font:500 15px/1.1 var(--f1);letter-spacing:.1em;color:#f6e3b8}
#nxcab>.cb-guide[hidden]{display:none}#nxcab>.cb-guide{position:absolute;inset:0;z-index:4;display:grid;place-items:center;background:rgba(4,3,10,.72);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px)}.cb-guide[hidden]{display:none}
.cb-guide>div{width:min(640px,92vw);padding:26px 26px 22px;border:1px solid rgba(214,202,255,.35);border-radius:12px;background:linear-gradient(180deg,rgba(26,20,52,.97),rgba(10,8,20,.98));box-shadow:inset 0 1px 0 rgba(214,202,255,.4),0 30px 80px -20px #000}
.cb-guide h3{margin:0;font:500 30px/1 var(--f1);letter-spacing:.14em;color:#f6e3b8}.cb-guide p{margin:8px 0 0;color:#cfc5e8;font:400 12px/1.6 var(--f2)}
.cb-guide ol{margin:16px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.cb-guide li{padding:12px;border:1px solid rgba(180,160,255,.2);background:rgba(14,10,30,.7);font:400 11px/1.5 var(--f2);color:#cfc5e8}
.cb-guide li b{display:block;margin-bottom:4px;font:500 14px/1 var(--f1);letter-spacing:.18em;color:#efeaff}.cb-guide .go{margin-top:16px;height:40px;padding:0 22px;border:1px solid rgba(var(--cbg),.7);background:rgba(var(--cbg),.12);color:#fff0cf;font:500 14px/1 var(--f1);letter-spacing:.3em}
#nxchud{position:fixed;inset:0;z-index:9998;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 50%,rgba(40,26,90,.82),rgba(4,3,10,.93));backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);opacity:0;pointer-events:none;transition:opacity .2s}
#nxchud.on{opacity:1;pointer-events:auto}#nxchud .b{display:grid;gap:14px;justify-items:center;font:500 13px/1 var(--f1);letter-spacing:.42em;color:#d6cbff;text-transform:uppercase}
#nxchud .n{font-size:30px;letter-spacing:.32em;color:#fff;text-shadow:0 0 18px rgba(150,122,255,.7)}#nxchud .n u{text-decoration:none;color:#f2cf86;text-shadow:0 0 16px rgba(240,200,120,.6)}
#nxchud .s{font:400 10px/1 var(--f2);letter-spacing:.26em;color:rgba(214,206,240,.6)}#nxchud .bar{width:min(340px,72vw);height:3px;background:rgba(150,122,255,.18);overflow:hidden}
#nxchud .bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#7b5cff,#f2cf86);box-shadow:0 0 12px rgba(150,122,255,.9)}#nxchud.on .bar i{animation:nxlb .9s cubic-bezier(.3,.7,.3,1) forwards}#nxchud.on .n{animation:nxlg .5s steps(2) 2}
@media (prefers-reduced-motion:reduce){#nxchud.on .n{animation:none}#nxchud.on .bar i{animation-duration:.2s}.cb-tl .d{animation:none}.cb-tl.hl .row.on .d{animation:none}}
@media (max-width:1180px){#nxcab{--cbr:clamp(280px,30vw,340px)}.cb-stats{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:860px){#nxcab{display:none;grid-template-columns:minmax(0,1fr);overflow-y:auto;overscroll-behavior:contain}.cab-on #nxcab{display:block}#nxcab::before,#nxcab::after{position:fixed}
.cb-side{padding:14px 12px 6px;border-right:0;background:none}.cb-logo b{font-size:32px}.cb-logo i{font-size:17px}.cb-logo .sub{font-size:9px}.cb-back{margin-top:12px}.cab-on #topr{transition:opacity .25s}.cab-sc #topr{opacity:0;pointer-events:none}
.cb-list{display:flex;gap:6px;overflow-x:auto;overflow-y:hidden;margin:0;padding:0 0 6px}.cb-chn{grid-template-columns:repeat(4,max-content);overflow-x:auto}.cb-case{flex:0 0 200px;margin:0}.cb-foot{display:none}
.cb-main{display:block;padding:6px 10px 24px}.cb-p{margin-bottom:12px}.cb-board{padding:14px 12px 12px}.cb-sus{margin-left:0;width:100%}.cb-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.cb-tl{max-height:62vh}.cb-sx.l{left:66px}.cb-tlh{flex-wrap:wrap}.cb-tlh .h{flex:1 1 100%}.cb-tab{max-height:none;overflow:visible}.cb-guide ol{grid-template-columns:minmax(0,1fr)}}'''


JS = MARK + r'''const NXCH={hood:{n:"ROBINHOOD",s:"HOOD",tx:"https://robinhoodchain.blockscout.com/tx/",ad:"https://robinhoodchain.blockscout.com/address/"},base:{n:"BASE",s:"BASE",tx:"https://basescan.org/tx/",ad:"https://basescan.org/address/"},ely:{n:"ELYSIUM",s:"ELY",tx:"https://elysium.kinetiq.xyz/explorer/tx/",ad:"https://elysium.kinetiq.xyz/explorer/address/"}};
const NXCB={u:"__URL__",d:null,p:null,cur:-1,sel:-1,hl:-1,tab:"clues",f:"all",ch:"all",q:"",links:1,el:null,st:{v:{},n:{},p:{},g:0,last:""},rows:null,lab:null,dt:null};
const NXCS={en:{mod:"NEXORA CABALS",load:"Loading module",dec:"Decrypting case files",ret:"Returning",sub:"WALLETS THAT MOVE TOGETHER · DETECTIVE MODE",back:"‹ NEXORA",files:"CASE FILES",q:"Search case, token or 0x…",all:"ALL",allch:"ALL CHAINS",trade:"PUBLIC TRADE",open:"OPEN",suspect:"SUSPECT",unsure:"INCONCLUSIVE",cleared:"CLEARED",
prog:(a,b)=>`CASES REVIEWED ${a} / ${b}`,cases:n=>`${n} CASES`,wal:"WALLETS",tok:"TOKENS",bought:"BOUGHT",held:"STILL HELD",real:"REALIZED",med:"MEDIAN MULTIPLE",prin:"PRINCIPAL",sus:"SUSPICION",
ty_sync:"SYNCHRONIZED ENTRY",ty_same:"SAME PATTERN",ty_multi:"MULTI-TOKEN",ty_bundle:"BUNDLE",sh_sync:"SYNC",sh_same:"PATTERN",sh_multi:"MULTI",sh_bundle:"BUNDLE",v3b:"NEW",v3p:n=>n?`OFF THE MAP · ${n} WALLET${n>1?"S":""}`:"NEW · V3 RESEARCH",v3t:n=>n?`${n} wallet${n>1?"s":""} of this group would be on the NEXORA map by score and results; left out for moving together.`:"Group found in the NEXORA V3 research.",
tl:"ENTRY TIMELINE · TIME AFTER LAUNCH · LOG SCALE",links:"LINKS",replay:"REPLAY",l_e:"FIRST ENTRY",l_g:"IN 2+ TOKENS",l_b:"SAME BLOCK",l_f:"RECEIVED FROM THE GROUP",l_w:"SYNC WINDOW",win:"SYNC",pre:"PRE",aftent:"AFTER ENTRY",lanes:"SCROLL FOR MORE TOKENS",ax:"WALLET",
noev:"No on-chain entries were found for these wallets in the scanned tokens.",clues:"CLUES",wallet:"WALLET",verdict:"VERDICT",read:"NEXORA'S READ",
readn:"No on-chain entries were found for these wallets yet. This case relies only on the NEXORA scan (public trades).",readp:s=>s>=70?"Several strong signals line up. Check the records before you decide.":s>=40?"Some signals line up. Compare the timelines before you decide.":"Weak signals. This group may be a coincidence.",
c_sync:(k,s,w)=>`${k} wallets bought ${s} within ${w}`,c_block:(k,s)=>`${k} wallets bought ${s} in the same block`,c_size:(k,s,p)=>`${k} wallets bought the same amount of ${s} (~${p}% of supply)`,
c_exit:(k,s,w)=>`${k} wallets sold ${s} within ${w}`,c_recur:(k,n)=>`${k} wallets entered ${n} of these tokens`,c_link:k=>`${k} token transfer${k>1?"s":""} between wallets of this group`,
s3:"STRONG",s2:"MEDIUM",s1:"WEAK",show:"SHOW",hide:"HIDE",noclue:"No strong clue in the records. Read the timeline before you decide.",
tip1:"Tip: tap a wallet row to open its records. Gold dots are wallets that entered more than one of these tokens.",
pick:"Select a wallet in the timeline.",first:"FIRST ENTRY",after:"AFTER LAUNCH",size:"SIZE",ofs:"OF SUPPLY",sale:"FIRST SALE",nosale:"NOT SOLD",src:"SOURCE",
pool:"POOL",from:w=>`FROM ${w}`,other:"OTHER WALLET",mint:"MINTED",tx:"TX ↗",exp:"EXPLORER ↗",debank:"DEBANK ↗",copy:"COPY",copied:"COPIED",pin:"MARK AS SUSPECT",pinned:"MARKED",none:"No entry found in this token.",
pts:"POINTS",inn:(a,b)=>`IN ${a} OF ${b} TOKENS`,trs:"TRANSFERS INSIDE THE GROUP",sent:"SENT",recv:"RECEIVED",yv:"YOUR VERDICT",notes:"CASE NOTES",nph:"Write what you found…",pins:"MARKED WALLETS",saved:"Saved in this browser only.",nopins:"No wallet marked in this case.",
foot:d=>`Real wallets from the NEXORA scan · snapshots: ${d} · timing from on-chain records · a group is a lead, not proof.`,
g_t:"DETECTIVE MODE",g_p:"Each case is a group of wallets that NEXORA kept off the main ranking. Your job: decide if they really move together.",
g1:["1 · PICK A CASE","Case files on the left, ranked by NEXORA."],g2:["2 · READ THE TIMELINE","One lane per token. Same row = same wallet. Gold band = the tightest entry window."],
g3:["3 · FOLLOW THE CLUES","Same second, same block, same size, transfers inside the group."],g4:["4 · GIVE YOUR VERDICT","Suspect, inconclusive or cleared. Notes stay in your browser."],go:"START INVESTIGATING"},
pt:{mod:"NEXORA CABALS",load:"Carregando módulo",dec:"Abrindo os arquivos dos casos",ret:"Voltando",sub:"CARTEIRAS QUE SE MOVEM JUNTAS · MODO DETETIVE",back:"‹ NEXORA",files:"ARQUIVOS DE CASOS",q:"Buscar caso, token ou 0x…",all:"TODOS",allch:"TODAS AS REDES",trade:"TRADE PÚBLICO",open:"ABERTOS",suspect:"SUSPEITO",unsure:"INCONCLUSIVO",cleared:"LIBERADO",
prog:(a,b)=>`CASOS REVISADOS ${a} / ${b}`,cases:n=>`${n} CASOS`,wal:"CARTEIRAS",tok:"TOKENS",bought:"COMPRADO",held:"EM CARTEIRA",real:"REALIZADO",med:"MÚLTIPLO MEDIANO",prin:"PRINCIPAL",sus:"SUSPEITA",
ty_sync:"ENTRADA SINCRONIZADA",ty_same:"MESMO PADRÃO",ty_multi:"VÁRIOS TOKENS",ty_bundle:"BUNDLE",sh_sync:"SINCRONIA",sh_same:"PADRÃO",sh_multi:"MULTI",sh_bundle:"BUNDLE",v3b:"NOVO",v3p:n=>n?`FORA DO MAPA · ${n} CARTEIRA${n>1?"S":""}`:"NOVO · PESQUISA V3",v3t:n=>n?`${n} carteira${n>1?"s":""} deste grupo estariam no mapa da NEXORA pela nota e pelos resultados; ficaram fora por se moverem juntas.`:"Grupo encontrado na pesquisa V3 da NEXORA.",
tl:"ENTRADAS · TEMPO APÓS O LANÇAMENTO · ESCALA LOG",links:"LIGAÇÕES",replay:"REPETIR",l_e:"PRIMEIRA ENTRADA",l_g:"EM 2+ TOKENS",l_b:"MESMO BLOCO",l_f:"RECEBEU DO GRUPO",l_w:"JANELA SINCRONIZADA",win:"SINCRONIA",pre:"PRÉ",aftent:"DEPOIS DA ENTRADA",lanes:"ROLE PARA VER MAIS TOKENS",ax:"CARTEIRA",
noev:"Nenhuma entrada na blockchain foi encontrada para estas carteiras nos tokens analisados.",clues:"PISTAS",wallet:"CARTEIRA",verdict:"VEREDITO",read:"LEITURA DA NEXORA",
readn:"Ainda não há entradas on-chain destas carteiras. Este caso se apoia só no scan da NEXORA (trades públicos).",readp:s=>s>=70?"Vários sinais fortes batem. Confira os registros antes de decidir.":s>=40?"Alguns sinais batem. Compare as linhas do tempo antes de decidir.":"Sinais fracos. Este grupo pode ser coincidência.",
c_sync:(k,s,w)=>`${k} carteiras compraram ${s} em ${w}`,c_block:(k,s)=>`${k} carteiras compraram ${s} no mesmo bloco`,c_size:(k,s,p)=>`${k} carteiras compraram a mesma quantidade de ${s} (~${p}% da oferta)`,
c_exit:(k,s,w)=>`${k} carteiras venderam ${s} em ${w}`,c_recur:(k,n)=>`${k} carteiras entraram em ${n} destes tokens`,c_link:k=>`${k} transferência${k>1?"s":""} de token entre carteiras do grupo`,
s3:"FORTE",s2:"MÉDIA",s1:"FRACA",show:"MOSTRAR",hide:"OCULTAR",noclue:"Nenhuma pista forte nos registros. Leia a linha do tempo antes de decidir.",
tip1:"Dica: toque na linha de uma carteira para abrir os registros. Pontos dourados são carteiras que entraram em mais de um destes tokens.",
pick:"Selecione uma carteira na linha do tempo.",first:"PRIMEIRA ENTRADA",after:"APÓS O LANÇAMENTO",size:"TAMANHO",ofs:"DA OFERTA",sale:"PRIMEIRA VENDA",nosale:"SEM VENDA",src:"ORIGEM",
pool:"POOL",from:w=>`DE ${w}`,other:"OUTRA CARTEIRA",mint:"CUNHADO",tx:"TX ↗",exp:"EXPLORADOR ↗",debank:"DEBANK ↗",copy:"COPIAR",copied:"COPIADO",pin:"MARCAR COMO SUSPEITA",pinned:"MARCADA",none:"Nenhuma entrada neste token.",
pts:"PONTOS",inn:(a,b)=>`EM ${a} DE ${b} TOKENS`,trs:"TRANSFERÊNCIAS DENTRO DO GRUPO",sent:"ENVIOU",recv:"RECEBEU",yv:"SEU VEREDITO",notes:"ANOTAÇÕES DO CASO",nph:"Escreva o que você encontrou…",pins:"CARTEIRAS MARCADAS",saved:"Salvo só neste navegador.",nopins:"Nenhuma carteira marcada neste caso.",
foot:d=>`Carteiras reais do scan da NEXORA · snapshots: ${d} · tempos tirados da blockchain · um grupo é uma pista, não uma prova.`,
g_t:"MODO DETETIVE",g_p:"Cada caso é um grupo de carteiras que a NEXORA deixou fora do ranking principal. Sua missão: decidir se elas se movem juntas mesmo.",
g1:["1 · ESCOLHA UM CASO","Os arquivos ficam à esquerda, na ordem da NEXORA."],g2:["2 · LEIA A LINHA DO TEMPO","Uma trilha por token. Mesma linha = mesma carteira. Faixa dourada = a janela de entrada mais apertada."],
g3:["3 · SIGA AS PISTAS","Mesmo segundo, mesmo bloco, mesmo tamanho, transferências dentro do grupo."],g4:["4 · DÊ SEU VEREDITO","Suspeito, inconclusivo ou liberado. As anotações ficam no seu navegador."],go:"COMEÇAR A INVESTIGAR"}};
function nxcbLg(){try{return typeof NXI!=="undefined"&&NXI.lang==="pt"?"pt":"en"}catch(e){return"en"}}
function nxcbT(k,...a){const d=NXCS[nxcbLg()],s=d[k]!=null?d[k]:NXCS.en[k];return typeof s==="function"?s(...a):s}
function nxcbE(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function nxcbS(){try{localStorage.setItem("nx_cab",JSON.stringify(NXCB.st))}catch(e){}}
function nxcbD(s){s=Math.max(0,s);if(s<1)return s.toFixed(1)+"s";if(s<60)return(s<10?s.toFixed(1):Math.round(s))+"s";if(s<3600)return Math.floor(s/60)+"m "+String(Math.round(s%60)).padStart(2,"0")+"s";if(s<86400)return Math.floor(s/3600)+"h "+String(Math.floor(s%3600/60)).padStart(2,"0")+"m";return Math.floor(s/86400)+"d "+Math.floor(s%86400/3600)+"h"}
function nxcbU(v){v=+v||0;return"$"+(v>=1e6?(v/1e6).toFixed(1)+"M":v>=1e3?(v/1e3).toFixed(v>=1e4?0:1)+"K":Math.round(v))}
function nxcbA(a){return"0x"+a.slice(0,4)+"…"+a.slice(-4)}
function nxcbDate(ts){const d=new Date(ts*1e3);return d.toISOString().replace("T"," ").slice(0,19)+" UTC"}
function nxcbSym(ti){const t=NXCB.d.T[ti],s=String(t[1]).toUpperCase(),c=NXCB.d.C[NXCB.cur];return"$"+s+(c&&c.L.some(j=>j!==ti&&String(NXCB.d.T[j][1]).toUpperCase()===s)?"·"+String(t[0]).slice(2,6).toUpperCase():"")}
function nxcbV(id){return NXCB.st.v[id]||"open"}
function nxcbHud(on,big,small){let h=document.getElementById("nxchud");if(!h){h=document.createElement("div");h.id="nxchud";h.dataset.noi18n=1;h.setAttribute("aria-hidden","true");h.innerHTML='<div class="b"><span class="t"></span><span class="n"></span><span class="s"></span><span class="bar"><i></i></span></div>';document.body.appendChild(h)}
if(!on){h.classList.remove("on");return}h.querySelector(".t").textContent=nxcbT(big==="NEXORA"?"ret":"load");h.querySelector(".n").innerHTML=big==="NEXORA"?"NEXORA":'NEXORA <u>CABALS</u>';h.querySelector(".s").textContent=small||"";h.classList.remove("on");h.offsetWidth;h.classList.add("on")}
function nxcbData(){if(NXCB.d)return Promise.resolve(NXCB.d);if(NXCB.p)return NXCB.p;NXCB.p=fetch(NXCB.u).then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>(NXCB.d=d)).catch(e=>{NXCB.p=null;throw e});return NXCB.p}
function nxcbOpen(id){if(NXC.on){const k=id?NXCB.d.C.findIndex(c=>c.id===id):-1;if(k>=0){const c=NXCB.d.C[k];NXCB.ch!=="all"&&c.ch!==NXCB.ch&&(NXCB.ch=c.ch,nxcbRender());nxcbCase(k)}return}try{i("metal");setTimeout(()=>i("swoosh"),120)}catch(e){}nxcbHud(1,"CABALS",nxcbT("dec"));const t0=performance.now();
nxcbData().then(()=>setTimeout(()=>{nxcbMount();NXC.on=!0;document.documentElement.classList.add("cab-on");NXCB.title=document.title;document.title="NEXORA CABALS";nxcbRender();const ix=id?NXCB.d.C.findIndex(c=>c.id===id):NXCB.d.C.findIndex(c=>c.id===NXCB.st.last);nxcbCase(ix>=0?ix:0);
requestAnimationFrame(()=>NXCB.el.classList.add("in"));setTimeout(()=>nxcbHud(0),180);NXCB.st.g||setTimeout(()=>nxcbGuide(1),500)},Math.max(0,980-(performance.now()-t0)))).catch(()=>{nxcbHud(0);try{i("err");m("The Cabals module could not load. Check your connection and try again.")}catch(e){}})}
function nxcbClose(){if(!NXC.on)return;try{i("rev")}catch(e){}nxcbHud(1,"NEXORA","");setTimeout(()=>{NXC.on=!1;NXCB.el.classList.remove("in");document.documentElement.classList.remove("cab-on","cab-sc");document.title=NXCB.title||document.title;nxcbTip();try{history.replaceState(null,"",location.pathname+location.search)}catch(e){}setTimeout(()=>nxcbHud(0),160)},520)}
function nxcbMount(){if(NXCB.el)return;const el=document.createElement("div");el.id="nxcab";el.dataset.noi18n=1;el.setAttribute("role","dialog");el.setAttribute("aria-modal","true");el.setAttribute("aria-label","NEXORA CABALS");
el.innerHTML='<aside class="cb-side"><div class="cb-logo"><b>NEXORA</b><i>CABALS</i><span class="sub"></span></div><button class="cb-back" data-a="back"></button><div class="cb-prog"><span></span><i><b></b></i></div><div class="cb-chn"></div><div class="cb-hd"><span class="h"></span><span class="cnt"></span></div><input class="cb-q" type="search" autocomplete="off" spellcheck="false"><div class="cb-flt"></div><div class="cb-list"></div><p class="cb-foot"></p></aside>'+
'<main class="cb-main"><section class="cb-p cb-board"><header class="cb-bh"><div class="cb-id"></div><div class="cb-ty"></div><div class="cb-sus"></div></header><div class="cb-stats"></div><div class="cb-tlh"><span class="h"></span><span class="cb-tla"><button data-a="links"></button><button data-a="replay"></button></span></div><div class="cb-tlw"><div class="cb-tl"></div><button class="cb-sx l" data-a="sl" hidden>‹</button><button class="cb-sx r" data-a="sr" hidden>›</button></div><div class="cb-leg"></div></section>'+
'<section class="cb-p cb-ev"><nav class="cb-tabs" role="tablist"><button role="tab" data-t="clues"></button><button role="tab" data-t="wallet"></button><button role="tab" data-t="verdict"></button></nav><div class="cb-tab"></div></section></main><div class="cb-tip"></div><div class="cb-guide" hidden></div>';
document.body.appendChild(el);NXCB.el=el;const q=el.querySelector(".cb-q");q.addEventListener("input",()=>{NXCB.q=q.value.trim().toLowerCase();nxcbList();const a=NXCB.q.replace(/^0x/,"");if(a.length>=6){const C=NXCB.d.C;for(let k=0;k<C.length;k++){const mi=C[k].m.findIndex(x=>x[0].startsWith(a));if(mi>=0){k!==NXCB.cur&&nxcbCase(k);nxcbSel(mi);break}}}});
el.addEventListener("click",nxcbClick);el.addEventListener("scroll",()=>document.documentElement.classList.toggle("cab-sc",el.scrollTop>60),{passive:!0});const tl=el.querySelector(".cb-tl");tl.addEventListener("mouseover",nxcbOver);tl.addEventListener("mouseout",e=>{e.relatedTarget&&e.target.closest(".d")&&!e.relatedTarget.closest(".d")&&nxcbTip()});
tl.addEventListener("keydown",e=>{const r=e.target.closest(".row");if(r&&(e.key==="Enter"||e.key===" ")){e.preventDefault();nxcbSel(+r.dataset.m)}});
el.addEventListener("input",e=>{if(e.target.classList.contains("cb-ta")){const c=NXCB.d.C[NXCB.cur];NXCB.st.n[c.id]=e.target.value;nxcbS()}});
let rz=0;addEventListener("resize",()=>{if(!NXC.on)return;clearTimeout(rz);rz=setTimeout(()=>nxcbTL(0),200)},{passive:!0});
new MutationObserver(()=>{NXC.on&&(nxcbRender(),nxcbBoard(0),nxcbEv())}).observe(document.documentElement,{attributes:!0,attributeFilter:["lang"]})}
function nxcbRender(){const el=NXCB.el,d=NXCB.d;el.querySelector(".cb-logo .sub").textContent=nxcbT("sub");el.querySelector(".cb-back").textContent=nxcbT("back");el.querySelector(".cb-side .cb-hd .h").textContent=nxcbT("files");
const nC=NXCB.ch==="all"?d.C.length:d.C.filter(c=>c.ch===NXCB.ch).length;el.querySelector(".cb-hd .cnt").textContent=nxcbT("cases",nC);el.querySelector(".cb-chn").innerHTML=["all","hood","base","ely"].filter(k=>k==="all"||(d.ch||{})[k]).map(k=>`<button data-ch="${k}" class="${k}" aria-pressed="${NXCB.ch===k}"><i></i>${k==="all"?nxcbT("allch"):NXCH[k].n}<small>${k==="all"?d.C.length:d.ch[k].n}</small></button>`).join("");el.querySelector(".cb-q").placeholder=nxcbT("q");el.querySelector(".cb-flt").innerHTML=["all","open","suspect","unsure","cleared"].map(f=>`<button data-f="${f}" aria-pressed="${NXCB.f===f}">${nxcbT(f)}</button>`).join("");
const fd=x=>{const sd=String(x||"").split("-");return sd.length===3?(nxcbLg()==="pt"?`${sd[2]}/${sd[1]}/${sd[0]}`:`${sd[1]}/${sd[2]}/${sd[0]}`):x};el.querySelector(".cb-foot").textContent=nxcbT("foot",Object.keys(d.ch||{}).map(k=>NXCH[k].n+" "+fd(d.ch[k].snap)).join(" · "));
el.querySelector(".cb-tlh .h").textContent=nxcbT("tl");el.querySelector('[data-a="links"]').textContent=nxcbT("links");el.querySelector('[data-a="links"]').setAttribute("aria-pressed",NXCB.links?"true":"false");el.querySelector('[data-a="replay"]').textContent=nxcbT("replay");
el.querySelectorAll(".cb-tabs button").forEach(b=>{b.textContent=nxcbT(b.dataset.t);b.setAttribute("aria-selected",b.dataset.t===NXCB.tab?"true":"false")});
el.querySelector(".cb-leg").innerHTML=[["",nxcbT("l_e")],["g",nxcbT("l_g")],["b",nxcbT("l_b")],["f",nxcbT("l_f")],["w",nxcbT("l_w")]].map(([c,t])=>`<span><i class="${c}"></i>${t}</span>`).join("");nxcbProg();nxcbList()}
function nxcbProg(){const C=NXCB.d.C,n=C.filter(c=>nxcbV(c.id)!=="open").length;NXCB.el.querySelector(".cb-prog span").textContent=nxcbT("prog",n,C.length);NXCB.el.querySelector(".cb-prog b").style.width=(100*n/C.length).toFixed(1)+"%"}
function nxcbList(){const C=NXCB.d.C,q=NXCB.q,a=q.replace(/^0x/,"");let h="";C.forEach((c,k)=>{const v=nxcbV(c.id);if(NXCB.f!=="all"&&v!==NXCB.f)return;if(NXCB.ch!=="all"&&c.ch!==NXCB.ch)return;
if(q&&!(c.id.toLowerCase().includes(q)||c.tk.toLowerCase().includes(q.replace(/^\$/,""))||(a.length>=4&&c.m.some(x=>x[0].startsWith(a)))))return;
h+=`<button class="cb-case${k===NXCB.cur?" on":""}" data-c="${k}"><span class="id">${c.id}</span><span class="vd ${v}">${nxcbT(v)}</span><span class="tk">$${nxcbE(c.tk.replace(/, /g," · $"))}</span><span class="mt">${c.v3?`<em class="chb v3" title="${nxcbE(nxcbT("v3t",c.dx))}">${nxcbT("v3b")}</em>`:""}<em class="chb ${c.ch}">${NXCH[c.ch].s}</em>${c.n} ${nxcbT("wal")} · ${c.ty.map(t=>nxcbT("sh_"+t)).join(" · ")}</span><span class="su" title="${nxcbT("sus")} ${c.sc}"><i style="width:${c.sc}%"></i></span></button>`});
NXCB.el.querySelector(".cb-list").innerHTML=h||`<p class="cb-empty">—</p>`}
function nxcbCase(k){if(k<0||!NXCB.d.C[k])return;NXCB.cur=k;NXCB.sel=-1;NXCB.hl=-1;const c=NXCB.d.C[k];NXCB.st.last=c.id;nxcbS();try{history.replaceState(null,"","#cabals/"+c.id)}catch(e){}
NXCB.el.querySelectorAll(".cb-case").forEach(b=>b.classList.toggle("on",+b.dataset.c===k));const on=NXCB.el.querySelector(".cb-case.on");on&&requestAnimationFrame(()=>on.scrollIntoView({block:"nearest",inline:"nearest"}));
nxcbPrep(c);nxcbBoard(1);NXCB.tab==="wallet"&&(NXCB.tab="clues");nxcbEv();try{i("tick")}catch(e){}}
function nxcbPrep(c){const T=NXCB.d.T,n=c.m.length,best=new Array(n).fill(Infinity),dt=c.e.map(e=>e[2]-T[c.L[e[1]]][2]);c.e.forEach((e,j)=>{best[e[0]]=Math.min(best[e[0]],dt[j])});
const rows=[...Array(n).keys()].sort((a,b)=>best[a]-best[b]||a-b),lab=new Array(n);rows.forEach((m,r)=>lab[m]="W-"+String(r+1).padStart(2,"0"));NXCB.rows=rows;NXCB.lab=lab;NXCB.dt=dt;
const per=new Array(n).fill(0);c.e.forEach(e=>per[e[0]]++);NXCB.per=per;const bl=new Set;c.c.forEach(x=>{x[0]==="block"&&x[3].forEach(m=>bl.add(x[2]+":"+m))});NXCB.bl=bl}
function nxcbBoard(anim){const c=NXCB.d.C[NXCB.cur],el=NXCB.el;if(!c)return;el.querySelector(".cb-id").textContent=c.id;el.querySelector(".cb-ty").innerHTML=`<span class="cb-pill ch ${c.ch}"><i></i>${NXCH[c.ch].n}</span>`+(c.v3?`<span class="cb-pill v3" title="${nxcbE(nxcbT("v3t",c.dx))}">${nxcbT("v3p",c.dx)}</span>`:"")+c.ty.map(t=>`<span class="cb-pill">${nxcbT("ty_"+t)}</span>`).join("")+(nxcbV(c.id)!=="open"?`<span class="cb-pill gd">${nxcbT(nxcbV(c.id))}</span>`:"");
el.querySelector(".cb-sus").innerHTML=`${nxcbT("sus")}<i><u style="width:${c.sc}%"></u></i><b>${c.e.length?c.sc:"—"}</b>`;const p=c.m.findIndex(x=>x[2]);
el.querySelector(".cb-stats").innerHTML=[[nxcbT("wal"),c.n],[nxcbT("tok"),c.L.length+" / "+c.tk.split(",").length],[nxcbT("bought"),nxcbU(c.b)],[nxcbT("real"),nxcbU(c.r)],[nxcbT("held"),nxcbU(c.h)],[nxcbT("prin"),p>=0?nxcbA(c.m[p][0]):"—"]].map(([a,b])=>`<div><small>${a}</small><b>${b}</b></div>`).join("");nxcbTL(anim)}
function nxcbX(dt,x0,w,D){const f=v=>Math.log10(1+Math.max(0,v)),a=x0+14,W=w-30;if(!D.br)return a+W*f(dt)/f(D.hi);const k=.13;return dt<=D.lo?a+W*k*f(dt)/f(D.lo):a+W*(k+(1-k)*(f(dt)-f(D.lo))/(f(D.hi)-f(D.lo)))}
function nxcbDom(c){return c.L.map((ti,li)=>{let lo=Infinity,hi=0;c.e.forEach((e,j)=>{if(e[1]===li){const d=Math.max(0,NXCB.dt[j]);lo=Math.min(lo,d);hi=Math.max(hi,d)}});if(lo===Infinity)lo=0;hi=Math.max(hi*1.18+2,lo*1.5+10,10);const f=v=>Math.log10(1+v),br=lo>3&&f(lo)>.3*f(hi);return{br,lo:br?lo/1.6:0,hi}})}
function nxcbSx(){const t=NXCB.el&&NXCB.el.querySelector(".cb-tl");if(!t)return;const l=NXCB.el.querySelector(".cb-sx.l"),r=NXCB.el.querySelector(".cb-sx.r"),m=t.scrollWidth-t.clientWidth;l.hidden=t.scrollLeft<8;r.hidden=m<8||t.scrollLeft>m-8;r.title=l.title=nxcbT("lanes")}
function nxcbTk(v){return v<60?v+"s":v<3600?v/60+"m":v<86400?v/3600+"h":v/86400+"d"}
function nxcbTL(anim){const c=NXCB.d.C[NXCB.cur],box=NXCB.el.querySelector(".cb-tl"),T=NXCB.d.T;if(!c)return;box.classList.toggle("nolinks",!NXCB.links);box.classList.toggle("hl",NXCB.hl>=0);
if(!c.e.length){box.innerHTML=`<p class="cb-empty">${nxcbT("noev")}</p>`;nxcbSx();return}const mob=matchMedia("(max-width:860px)").matches,n=c.m.length,nL=c.L.length,lw=mob?62:128,BW=Math.max(300,box.clientWidth-2),laneW=Math.max(mob?190:210,(BW-lw-6)/nL),W=Math.round(laneW*nL+6),rh=Math.max(16,Math.min(30,Math.round((mob?380:Math.max(300,box.clientHeight-80))/n))),top=4,H=top+n*rh+10,HH=66;
const D=nxcbDom(c),hlm=NXCB.hl>=0?new Set(c.c[NXCB.hl][3]):null,rad=Math.max(3.4,Math.min(6.5,rh*.3)),NICE=[1,2,5,10,20,30,60,120,300,600,1200,1800,3600,7200,21600,43200,86400,172800,259200,604800,1209600,2592000,5184000,7776000];
let h=`<svg width="${W}" height="${HH}" viewBox="0 0 ${W} ${HH}" aria-hidden="true">`,s=`<svg class="bd" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${nxcbT("tl")}"><defs><radialGradient id="cbv" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#f0eaff"/><stop offset=".55" stop-color="#8c70ff"/><stop offset="1" stop-color="#3c288c"/></radialGradient><radialGradient id="cbg" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff6de"/><stop offset=".55" stop-color="#e8be6e"/><stop offset="1" stop-color="#78561e"/></radialGradient></defs>`,lb=`<svg class="lb" width="${lw}" height="${H}" viewBox="0 0 ${lw} ${H}" aria-hidden="true">`;
c.L.forEach((ti,li)=>{const x0=li*laneW,d=D[li],X=v=>nxcbX(v,x0,laneW,d),cnt=c.e.filter(e=>e[1]===li).length,sym=nxcbE(nxcbSym(ti)),pw=Math.min(laneW-20,sym.length*8.2+74);
h+=`<g class="lhd"><rect x="${x0+8}" y="4" width="${pw}" height="24" rx="12"/><text x="${x0+20}" y="20">${sym}<tspan class="n" dx="8">${cnt}/${n}${T[ti][3]?" ≈":""}</tspan></text></g>`;
li&&(h+=`<line class="lsep" x1="${x0}" y1="0" x2="${x0}" y2="${HH}"/>`,s+=`<line class="lsep" x1="${x0}" y1="0" x2="${x0}" y2="${H}"/>`);
const t0=X(0);let lx=t0;h+=`<line class="tk0" x1="${t0}" y1="${HH-6}" x2="${t0}" y2="${HH}"/><text class="tkl" x="${t0}" y="${HH-10}">T0</text>`;s+=`<line class="tick t0" x1="${t0}" y1="0" x2="${t0}" y2="${H}"/>`;
if(d.br){const bx=X(d.lo);h+=`<text class="brk" x="${bx-4}" y="${HH-9}">≈</text>`;s+=`<line class="brkl" x1="${bx-4}" y1="0" x2="${bx-4}" y2="${H}"/>`;lx=bx}
NICE.forEach(v=>{if(v<=d.lo||v>=d.hi)return;const x=X(v);if(x-lx<40||x0+laneW-x<22)return;lx=x;h+=`<line class="tkm" x1="${x}" y1="${HH-6}" x2="${x}" y2="${HH}"/><text class="tkl" x="${x}" y="${HH-10}">${nxcbTk(v)}</text>`;s+=`<line class="tick" x1="${x}" y1="0" x2="${x}" y2="${H}"/>`});
h+=`<line class="lax" x1="${x0+10}" y1="${HH-.5}" x2="${x0+laneW-12}" y2="${HH-.5}"/>`;
const sc=c.c.find(x=>x[0]==="sync"&&x[2]===li);if(sc){const ds=c.e.map((e,j)=>e[1]===li&&sc[3].includes(e[0])?NXCB.dt[j]:null).filter(v=>v!=null),a=X(Math.min(...ds))-6,b=X(Math.max(...ds))+6;
s+=`<rect class="band" x="${a}" y="1" width="${Math.max(12,b-a)}" height="${H-2}" rx="4"/>`;h+=`<rect class="bandh" x="${a}" y="${HH-6}" width="${Math.max(12,b-a)}" height="6"/><text class="bandl" x="${Math.max(x0+10,Math.min(a,x0+laneW-118))}" y="42">${nxcbT("win")} · ${nxcbD(sc[4])}</text>`}});
NXCB.rows.forEach((m,r)=>{const y=top+r*rh,pr=c.m[m][2],cl=`row${r%2?" z":""}${m===NXCB.sel?" sel":""}${hlm&&hlm.has(m)?" on":""}`;
lb+=`<g class="${cl}" data-m="${m}"><rect class="rowbg" x="0" y="${y}" width="${lw}" height="${rh}"/><text class="lab${pr?" p":""}" x="8" y="${y+rh/2+4}">${pr?"★ ":""}${NXCB.lab[m]}${rh>=18&&!mob?`<tspan dx="6" font-size="9.5" fill="#8e88a8">${nxcbA(c.m[m][0]).slice(0,6)}</tspan>`:""}</text></g>`;
s+=`<g class="${cl}" data-m="${m}" tabindex="0" role="button" aria-label="${NXCB.lab[m]} ${nxcbA(c.m[m][0])}"><rect class="rowbg" x="0" y="${y}" width="${W}" height="${rh}"/>`;
const pts=[];c.e.forEach((e,j)=>{if(e[0]!==m)return;const li=e[1],x=nxcbX(NXCB.dt[j],li*laneW,laneW,D[li]);pts.push([li,x]);const g=NXCB.per[m]>=2,cls="d"+(NXCB.bl.has(li+":"+m)?" b":"")+(e[4]>=0?" f":""),dl=anim?Math.round(80+900*(x-li*laneW)/laneW):0;
NXCB.dt[j]<0&&(s+=`<text class="pre" x="${x-4}" y="${y+rh/2-rad-2}">${nxcbT("pre")}</text>`);s+=`<circle class="${cls}" data-j="${j}" cx="${x.toFixed(1)}" cy="${(y+rh/2).toFixed(1)}" r="${rad}" fill="url(#${g?"cbg":"cbv"})" style="--d:${dl}ms"/>`});
if(pts.length>1){pts.sort((a,b)=>a[0]-b[0]);s+=`<path class="cn" d="M${pts.map(p=>p[1].toFixed(1)+" "+(y+rh/2).toFixed(1)).join(" L")}"/>`}s+="</g>"});
const st=box.scrollTop,sl=box.scrollLeft;box.innerHTML=`<div class="hd"><div class="c0" style="width:${lw}px">${nxcbT("ax")}</div>${h}</svg></div><div class="bw">${lb}</svg>${s}</svg></div>`;box.scrollTop=st;box.scrollLeft=sl;box.onscroll||(box.onscroll=nxcbSx);nxcbSx();anim||box.querySelectorAll(".d").forEach(d=>d.style.animation="none")}
function nxcbClue(x){const s=x[2]>=0?nxcbSym(NXCB.d.C[NXCB.cur].L[x[2]]):"";switch(x[0]){case"sync":return nxcbT("c_sync",x[3].length,s,nxcbD(x[4]));case"block":return nxcbT("c_block",x[3].length,s);case"size":return nxcbT("c_size",x[3].length,s,(+x[4]).toPrecision(2));case"exit":return nxcbT("c_exit",x[3].length,s,nxcbD(x[4]));case"recur":return nxcbT("c_recur",x[4],x[5]);case"link":return nxcbT("c_link",x[4])}return""}
function nxcbEv(){const c=NXCB.d.C[NXCB.cur],box=NXCB.el.querySelector(".cb-tab");if(!c)return;NXCB.el.querySelectorAll(".cb-tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.t===NXCB.tab?"true":"false"));let h="";
if(NXCB.tab==="clues"){h=`<div class="cb-read"><small>${nxcbT("read")}</small><b>${c.e.length?c.sc+" / 100":"—"}</b><p>${c.e.length?nxcbT("readp",c.sc):nxcbT("readn")}</p></div>`;h+=c.c.length?`<ol class="cb-cl">${c.c.map((x,k)=>`<li class="s${x[1]}${k===NXCB.hl?" on":""}"><i class="ic"></i><div><b>${nxcbE(nxcbClue(x))}</b><small>${nxcbT("s"+x[1])}</small></div><button data-h="${k}">${k===NXCB.hl?nxcbT("hide"):nxcbT("show")}</button></li>`).join("")}</ol>`:`<p class="cb-note">${nxcbT("noclue")}</p>`;h+=`<p class="cb-note">${nxcbT("tip1")}</p>`}
else if(NXCB.tab==="wallet"){const m=NXCB.sel;if(m<0)h=`<p class="cb-note">${nxcbT("pick")}</p>`;else{const w=c.m[m],a="0x"+w[0],pin=!!(NXCB.st.p[c.id]||[]).includes(w[0]);h=`<div class="cb-w"><h4>${w[2]?"★ ":""}${NXCB.lab[m]} <span>${nxcbA(w[0])}</span></h4><div class="k">${w[2]?nxcbT("prin")+" · ":""}${nxcbT("pts")} ${w[1]} · ${nxcbT("inn",NXCB.per[m],c.L.length)}</div>`;
c.L.forEach((ti,li)=>{const j=c.e.findIndex(e=>e[0]===m&&e[1]===li);h+=`<div class="cb-rec"><div class="h"><span class="cb-pill">${nxcbE(nxcbSym(ti))}</span>${j>=0&&c.e[j][3]?`<a href="${NXCH[c.ch].tx}0x${c.e[j][3]}" target="_blank" rel="noopener noreferrer">${nxcbT("tx")}</a>`:""}</div>`;
if(j<0)h+=`<div class="none">${nxcbT("none")}</div>`;else{const e=c.e[j],d=NXCB.dt[j],src=e[4]>=0?nxcbT("from",NXCB.lab[e[4]]):e[4]===-1?nxcbT("pool"):e[4]===-3?nxcbT("mint"):e[4]===-4?nxcbT("trade"):nxcbT("other");
h+=`<div><small>${nxcbT("first")}</small><b class="g">${d<0?"−"+nxcbD(-d):"+"+nxcbD(d)}</b><small>${nxcbT("after")}</small></div><div><small>${nxcbT("size")}</small><b>${e[5]?(+e[5]).toPrecision(2)+"%":"—"}</b><small>${nxcbT("ofs")}</small></div><div><small>${nxcbT("sale")}</small><b>${e[6]?"+"+nxcbD(e[6]-e[2]):nxcbT("nosale")}</b>${e[6]?`<small>${nxcbT("aftent")}</small>`:""}</div><div><small>${nxcbT("src")}</small><b>${src}</b></div><div style="grid-column:1/-1"><small>${nxcbDate(e[2])}</small></div>`}h+="</div>"});
const lk=c.l.filter(x=>x[0]===m||x[1]===m);lk.length&&(h+=`<span class="cb-lbl">${nxcbT("trs")}</span><div class="cb-lk">${lk.slice(0,20).map(x=>`<div><span>${x[0]===m?nxcbT("sent")+" → "+NXCB.lab[x[1]]:nxcbT("recv")+" ← "+NXCB.lab[x[0]]} · ${nxcbE(nxcbSym(x[2]))}</span><a href="${NXCH[c.ch].tx}0x${x[4]}" target="_blank" rel="noopener noreferrer">${nxcbT("tx")}</a></div>`).join("")}</div>`);
h+=`<div class="cb-act"><button class="pin" data-a="pin" aria-pressed="${pin}">${pin?nxcbT("pinned"):nxcbT("pin")}</button><button data-a="copy">${nxcbT("copy")}</button><a href="${NXCH[c.ch].ad}${a}" target="_blank" rel="noopener noreferrer">${nxcbT("exp")}</a><a href="https://debank.com/profile/${a}" target="_blank" rel="noopener noreferrer">${nxcbT("debank")}</a></div></div>`}}
else{const v=nxcbV(c.id),pins=NXCB.st.p[c.id]||[];h=`<span class="cb-lbl" style="margin-top:0">${nxcbT("yv")}</span><div class="cb-vd">${["suspect","unsure","cleared"].map(x=>`<button class="${x}" data-v="${x}" aria-pressed="${v===x}">${nxcbT(x)}</button>`).join("")}</div><span class="cb-lbl">${nxcbT("notes")}</span><textarea class="cb-ta" placeholder="${nxcbT("nph")}">${nxcbE(NXCB.st.n[c.id]||"")}</textarea>`;
h+=`<span class="cb-lbl">${nxcbT("pins")}</span><div class="cb-pins">${pins.length?pins.map(a=>{const m=c.m.findIndex(x=>x[0]===a);return`<button data-s="${m}"><span>${m>=0?NXCB.lab[m]:""} · ${nxcbA(a)}</span><span>›</span></button>`}).join(""):`<p class="cb-note" style="margin:0">${nxcbT("nopins")}</p>`}</div><p class="cb-note">${nxcbT("saved")}</p>`}box.innerHTML=h}
function nxcbSel(m){NXCB.sel=m;NXCB.tab="wallet";NXCB.el.querySelectorAll(".cb-tl .row").forEach(r=>r.classList.toggle("sel",+r.dataset.m===m));nxcbEv();try{i("tick")}catch(e){}const r=NXCB.el.querySelector(`.cb-tl .row[data-m="${m}"]`);if(r){const a=[];for(let p=r.parentElement;p;p=p.parentElement)a.push([p,p.scrollLeft]);r.scrollIntoView({block:"nearest",inline:"nearest"});a.forEach(([p,x])=>p.scrollLeft=x)}}
function nxcbClick(e){const t=e.target,b=t.closest("button,[data-m]");if(!b)return;const C=NXCB.d.C,c=C[NXCB.cur];
if(b.dataset.c!=null)return nxcbCase(+b.dataset.c);if(b.dataset.f)return NXCB.f=b.dataset.f,nxcbRender();if(b.dataset.ch){NXCB.ch=b.dataset.ch;nxcbRender();if(NXCB.ch!=="all"&&C[NXCB.cur].ch!==NXCB.ch){const k=C.findIndex(x=>x.ch===NXCB.ch);k>=0&&nxcbCase(k)}try{i("tick")}catch(x){}return}if(b.dataset.t)return NXCB.tab=b.dataset.t,nxcbEv();if(b.dataset.h!=null){const k=+b.dataset.h;NXCB.hl=NXCB.hl===k?-1:k;nxcbTL(0);nxcbEv();return}
if(b.dataset.s!=null){+b.dataset.s>=0&&nxcbSel(+b.dataset.s);return}if(b.dataset.v){NXCB.st.v[c.id]=nxcbV(c.id)===b.dataset.v?"open":b.dataset.v;nxcbS();try{i("pulse")}catch(x){}nxcbProg();nxcbList();nxcbBoard(0);nxcbEv();return}
if(b.classList.contains("row"))return nxcbSel(+b.dataset.m);const a=b.dataset.a;if(a==="back")return nxcbClose();if(a==="links"){NXCB.links=!NXCB.links;b.setAttribute("aria-pressed",NXCB.links?"true":"false");NXCB.el.querySelector(".cb-tl").classList.toggle("nolinks",!NXCB.links);return}
if(a==="replay")return nxcbTL(1);if(a==="sl"||a==="sr"){const t=NXCB.el.querySelector(".cb-tl");t.scrollBy({left:(a==="sr"?1:-1)*Math.max(200,t.clientWidth*.6),behavior:"smooth"});return}if(a==="pin"){const w=c.m[NXCB.sel][0],L=NXCB.st.p[c.id]=NXCB.st.p[c.id]||[],k=L.indexOf(w);k>=0?L.splice(k,1):L.push(w);nxcbS();nxcbEv();return}
if(a==="copy"){const w="0x"+c.m[NXCB.sel][0];try{navigator.clipboard.writeText(w)}catch(x){}b.textContent=nxcbT("copied");setTimeout(()=>{b.isConnected&&(b.textContent=nxcbT("copy"))},1200);return}if(a==="guide"){NXCB.st.g=1;nxcbS();nxcbGuide(0)}}
function nxcbOver(e){const d=e.target.closest(".d");if(!d)return;const c=NXCB.d.C[NXCB.cur],j=+d.dataset.j,x=c.e[j],tip=NXCB.el.querySelector(".cb-tip"),dd=NXCB.dt[j];
tip.innerHTML=`<b>${NXCB.lab[x[0]]}</b> · ${nxcbA(c.m[x[0]][0])}<br>${nxcbE(nxcbSym(c.L[x[1]]))} · ${dd<0?"−"+nxcbD(-dd):"+"+nxcbD(dd)} ${nxcbT("after").toLowerCase()}${x[5]?"<br>"+nxcbT("size").toLowerCase()+" "+(+x[5]).toPrecision(2)+"% "+nxcbT("ofs").toLowerCase():""}${x[4]>=0?"<br>"+nxcbT("from",NXCB.lab[x[4]]).toLowerCase():""}`;
const r=d.getBoundingClientRect();tip.style.left=Math.min(innerWidth-290,r.right+10)+"px";tip.style.top=Math.max(8,r.top-10)+"px";tip.classList.add("on")}
function nxcbTip(){const t=NXCB.el&&NXCB.el.querySelector(".cb-tip");t&&t.classList.remove("on")}
function nxcbGuide(on){const g=NXCB.el.querySelector(".cb-guide");if(!on){g.hidden=!0;return}const s=k=>{const v=nxcbT(k);return`<li><b>${v[0]}</b>${v[1]}</li>`};g.innerHTML=`<div><h3>${nxcbT("g_t")}</h3><p>${nxcbT("g_p")}</p><ol>${s("g1")+s("g2")+s("g3")+s("g4")}</ol><button class="go" data-a="guide">${nxcbT("go")}</button></div>`;g.hidden=!1;setTimeout(()=>{const b=g.querySelector(".go");b&&b.focus({preventScroll:!0})},60)}
(function(){try{const s=JSON.parse(localStorage.getItem("nx_cab")||"null");s&&Object.assign(NXCB.st,s)}catch(e){}
const btn=document.getElementById("nxcabb");btn&&btn.addEventListener("click",e=>{e.stopPropagation();nxcbOpen()});
document.body.addEventListener("keydown",e=>{if(!NXC.on)return;if(e.key==="Escape"){e.stopPropagation();if(/INPUT|TEXTAREA/.test(document.activeElement.tagName))return void document.activeElement.blur();const g=NXCB.el.querySelector(".cb-guide");if(!g.hidden){NXCB.st.g=1;nxcbS();return void nxcbGuide(0)}return void nxcbClose()}
if(!/INPUT|TEXTAREA/.test(document.activeElement.tagName)&&e.key!=="m"&&e.key!=="M")e.stopPropagation()});
const go=()=>{const h=location.hash.match(/^#cabals(?:\/([\w-]+))?/);if(!h)return;let k=0;const w=()=>{try{if(!Tt)return void nxcbOpen(h[1]||"")}catch(x){}++k<200&&setTimeout(w,300)};w()};go();addEventListener("hashchange",()=>{const h=location.hash.match(/^#cabals(?:\/([\w-]+))?/);if(!h)return;if(!NXC.on)return go();h[1]&&NXCB.d&&NXCB.d.C[NXCB.cur]&&h[1]!==NXCB.d.C[NXCB.cur].id&&nxcbOpen(h[1])})})();
'''


def apply(html: str) -> str:
    if MARK in html:
        return html
    old = sorted(glob.glob(os.path.join(ROOT, 'assets', 'cabals.*.json')))
    if not os.path.exists(os.path.join(ROOT, 'data', 'nexora_cabal_evidence.json')) and old:
        # sem o arquivo de evidências: mantém o pacote já publicado em vez de gerar um vazio
        url, size = 'assets/' + os.path.basename(old[0]), os.path.getsize(old[0])
        pack = json.load(open(old[0]))
    else:
        pack = build_pack(os.path.join(ROOT, 'data'))
        url, size = write_pack(pack)
    print(f'cabals: {len(pack["C"])} casos, {len(pack["T"])} tokens, pacote {size/1024:.0f} KB ({url})')

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'cabals: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    once('</head>', '<script>var NXC={on:!1}</script></head>')
    lock = '<li><button class="mi lock" data-nav data-menu="lock"><span class="bul"></span>...<span class="lk">LOCKED</span></button></li>'
    if html.count(lock) < 1:
        raise SystemExit('cabals: item LOCKED do menu não encontrado')
    html = html.replace(lock, '<li><button class="mi nxcab" id="nxcabb" data-nav data-menu="cabals" title="NEXORA CABALS">'
                        '<span class="bul"></span>03  CABALS<span class="nw">IN TEST</span></button></li>', 1)
    # clique pelo teclado (Enter no menu) também abre, e B("cabals") nunca é chamado
    once('if(n)"lock"===n.dataset.menu?(', 'if(n)"cabals"===n.dataset.menu?nxcbOpen():"lock"===n.dataset.menu?(')
    # animações do site principal ficam paradas com a NEXORA CABALS aberta
    once('!a.matches&&!Ht.open){', '!a.matches&&!Ht.open&&!NXC.on){')
    once('!document.hidden&&!Tt&&!Ht.open){t.clearRect', '!document.hidden&&!Tt&&!Ht.open&&!NXC.on){t.clearRect')
    once('||document.hidden||Ht.open)return void requestAnimationFrame(e)', '||document.hidden||Ht.open||NXC.on)return void requestAnimationFrame(e)')
    once('function P(e,t,n=!0,a){', JS.replace('__URL__', url) + 'function P(e,t,n=!0,a){')
    return html
