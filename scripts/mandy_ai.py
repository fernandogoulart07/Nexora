"""Mandy conversando de verdade, gastando pouco (pedido do dono, 03/12/2026). Aplicado pelo scripts/build_site.py.

Como funciona:
1. O motor local do site (palavras-chave, grátis e instantâneo) responde primeiro.
2. Só quando ele cai em "não entendi" a pergunta vai para /api/mandy (Claude Haiku, resposta curta).
   Antes, com o cérebro ligado, TODA pergunta ia para a IA levando todos os dados do site (50 wallets + 369
   tokens) a cada vez. Agora o site manda só a pergunta, a tela atual, 4 falas de histórico e o idioma; os
   dados ficam no servidor (api/_mandy_data.json, gerado aqui) e entram no cache de prompt.
3. Sem ANTHROPIC_API_KEY na Vercel, o servidor diz ready:false e tudo continua como antes (só respostas locais).
"""
import json
import os
import re

MARK = '/*nx-ai*/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'api', '_mandy_data.json')


def status(s):
    return 'elite' if s >= 90 else 'strong' if s >= 80 else 'watch'


def money(v):
    v = float(v or 0)
    for d, u in ((1e9, 'B'), (1e6, 'M'), (1e3, 'K')):
        if abs(v) >= d:
            return f'${v / d:.1f}{u}'
    return f'${v:.0f}'


V3_ABOUT = ('The main map shows scored Robinhood Chain and Base wallets (NEXORA Score from their last 30 days of on-chain trades, '
            'all on the watchlist, none approved) and a low-cap token radar (tokens under observation, never a buy signal). '
            'Mandy Files (menu 03) is a detective page with real cases read on Robinhood Chain, each one with a scene to play and the transactions.')
V3_ACTIONS = ('Site actions with this data: for the bubble map choose open_map (target "radar", "wallets", a token ID or a '
              'wallet number); for the token radar or the best tokens choose show_radar; for what the watched wallets are '
              'buying or doing now choose live_activity (the site writes the live numbers, so keep say short and generic); '
              'to buy a token choose buy_token with its ID: the site shows the BUY TOKEN menu (FOMO, Altcoinist, BasedBot). '
              'Explain how to buy, never whether to buy.')


def _date(ts):
    import datetime
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d') if ts else '?'


def _stays(m):
    return '' if not isinstance(m, (int, float)) else f"usually stays {'under 1 minute' if m < 1 else f'{round(m)} minutes' if m < 90 else f'{round(m / 60)} hours' if m < 2880 else f'{round(m / 1440)} days'} in a token, "


def export_v3(ee, te, ne, top_tokens=60):
    """carteiras_v3 (Fase Y): carteiras pontuadas e radar de tokens no prompt da Mandy (fatos on-chain, nunca o método)."""
    cats = {'NEW': 'just launched or new ticker', 'CURVE': 'on launchpad', 'GRADUATED': 'graduated', 'VOLUME': 'high volume',
            'SUPPORT': 'at support'}
    rows = [V3_ACTIONS,
            'Most of these wallets leave a token fast. That a watched wallet bought a token does not mean it is still in: the live balances are on the page of the token.',
            'SCORED WALLETS (Robinhood Chain and Base; # = position on the site; WATCHLIST, not approved):']
    for w in sorted(ee, key=lambda x: x.get('rank') or 999):
        wr = f"{round(100 * w['wr'])}% in profit" if isinstance(w.get('wr'), (int, float)) else 'win rate unknown'
        rows.append(f"[{w['id']}] #{w.get('rank')} {w['a']} on {'Base' if w.get('net') == 'base' else 'Robinhood Chain'}, NEXORA Score {w['s']}, {w.get('closed', 0)} closed positions, {wr}, "
                    f"realized {money(w.get('rpnl'))}, holding {money(w.get('openUsd'))}, {_stays(w.get('hd'))}last trade {_date(w.get('lastAt'))}")
    # Radar = only the deep-checked tokens (deep_dev.py), as on the site's radar list (owner: "o top 5 deve ser 100% limpo").
    radar = sorted((t for t in te if not t.get('fl') and ((t.get('rel') and t.get('dp')) or t.get('dpb'))), key=lambda t: t['br'] if t.get('dpb') else t['rel'])[:top_tokens]
    rows.append(f'TOKEN RADAR ({len(radar)} tokens; only tokens that passed the NEXORA filter: '
                'minimum value and liquidity, volume by today\'s market (that standard is internal: say only no volume or high volume), buys in the last 24 h, no price collapse, contract checked, real sellers, '
                'no volume bot and a dev who never sold, not even through a wallet he funded. Still watch-only, never approved, '
                'not a buy signal. A token that is '
                'not in this list is OUT of the filter: never call it good, never send the user to buy it. # = position at the '
                'last radar run; on the site the position is live: a token that falls out of the live filter leaves the list and '
                'the ones below move up, so if the user sees another number, the site is right):')
    for rank, t in enumerate(radar, 1):
        n = sum(1 for x in ne if x[1] == t['id'])
        val = t.get('fdv') if isinstance(t.get('fdv'), (int, float)) else t.get('mcap')
        mom = ', '.join(cats[c] for c in t.get('cats', []) if c in cats) or 'no moment tag'
        rows.append(f"[{t['id']}] #{rank} {t['sym']} on {'Base' if t['chain'] == 'base' else 'Robinhood Chain'}, FDV {money(val)}, liquidity {money(t.get('liq'))}, 24h volume "
                    f"{money(t.get('vol24'))}, launched {_date(t.get('born'))}, {mom}, bought by {n} watched wallets"
                    f"{', launchpad ' + t['lp'].capitalize() if t.get('lp') else ''}, status {t.get('status', 'QUARANTINE')}")
    for t in te:
        if t.get('fl'):                                    # taken out by hand (token_gate.FLAGGED)
            rows.append(f"RED FLAG, OUT FOR GOOD: {t['sym']} on Robinhood Chain. The project vanished: {' and '.join({'X_GONE': 'its X account no longer exists', 'SITE_GONE': 'its website is offline'}[c] for c in t['fl']['why'])} "
                        f"(checked {_date(t['fl']['at'])}). No sale by the dev was found on the chain. Never call it good, never send the user to buy it.")
    with open(OUT, 'w') as f:
        json.dump({'about': V3_ABOUT, 'text': '\n'.join(rows)}, f, ensure_ascii=False)
        f.write('\n')


def export(ee, te, ne, top_tokens=80, *, research=None):
    """Resumo compacto (texto) dos dados do site para o prompt da Mandy no servidor."""
    if ee and all(w.get('v3') for w in ee):
        return export_v3(ee, te, ne)
    if research:
        rows = [
            'HISTORICAL RESEARCH ONLY. All tracked wallets are under observation.',
            'Do not name a best wallet, infer profit or balances, or present any asset as a live opportunity.',
            f"Snapshot {research['observed_at']}: {len(ee)} wallets, {len(te)} historical tokens.",
        ]
        with open(OUT, 'w') as f:
            json.dump({'text': '\n'.join(rows)}, f, ensure_ascii=False)
            f.write('\n')
        return
    sym = {t['id']: t['sym'] for t in te}
    rows = ['WALLETS:']
    for i, w in enumerate(ee, 1):
        pos = sorted((x for x in ne if x[0] == w['id'] and x[2] > 0), key=lambda x: -x[2])[:3]
        held = ', '.join(f'{sym.get(x[1], "?")} {x[2]:.0f}%' for x in pos) or 'no open position'
        rows.append(f'[{w["id"]}] #{i} {w["a"]} score {w["s"]} {status(w["s"])}, best trade {w["win"]}x, '
                    f'risk {w["risk"].lower()}, holds {held}')
    rows.append(f'TOKENS (top {min(top_tokens, len(te))} of {len(te)}):')
    for i, t in enumerate(te[:top_tokens], 1):
        n = sum(1 for x in ne if x[1] == t['id'])
        rows.append(f'[{t["id"]}] #{i} {t["sym"]} score {t["s"]} {t["sig"].lower()}, {n} smart wallets, '
                    f'liquidity {money(t["liq"])}, risk {t["risk"].lower()}')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump({'text': '\n'.join(rows)}, f, ensure_ascii=False)
        f.write('\n')


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'mandy_ai: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('const Pe={endpoint:"",timeout:15e3,history:6}', MARK + 'const Pe={endpoint:"/api/mandy",timeout:12e3,history:4}')
    # só vai para a IA o que o motor local não entendeu (I.f = pedido do motor local)
    once('!Be.ready||Ye(Fe(e)))return L(e);', '!Be.ready||Ye(Fe(e))||!I.f)return I.f=0,L(e);I.f=0;')
    # não manda mais todos os dados a cada pergunta: o servidor já tem; manda o idioma
    m = re.search(r',data:Be\.snap\|\|\(Be\.snap=\{wallets:.*?signals:ge\.slice\(0,6\)\.map\(e=>e\[0\]\+": "\+e\[2\]\)\}\)', html)
    if not m:
        raise SystemExit('mandy_ai: envio dos dados não encontrado')
    html = html[:m.start()] + ',lang:typeof NXI!=="undefined"?NXI.lang:"en"' + html[m.end():]
    # "não entendi" do motor local → pergunta para a IA
    once("""{text:"I didn't catch that. Try a token name, a wallet like wallet 2, or paste a CA or wallet address."}}(e);t.act?""",
         """{text:"I didn't catch that. Try a token name, a wallet like wallet 2, or paste a CA or wallet address."}}(e);if(Be.ready&&!L.na&&/^I didn't catch that/.test(t.text))return void(I.f=1,I(e));t.act?""")
    # a resposta genérica "o que é..." passa a ir para a IA (fica local só quando falam de NEXORA)
    once('return De(t,"nexora","what is","o que e","about","sobre","how does","como funciona")?',
         'return(Be.ready&&!L.na?qe(t,"nexora"):De(t,"nexora","what is","o que e","about","sobre","how does","como funciona"))?')
    # se a IA falhar, resposta local (sem voltar para a IA)
    once('catch(t){S(!1),Oe.on&&L(e)}', 'catch(t){S(!1),Oe.on&&(L.na=1,L(e),L.na=0)}')
    # histórico para a IA no idioma da conversa (o motor local responde em inglês e o site traduz)
    once('t.act?t.act(t.text):m(t.text),M(e,t.text)}', 't.act?t.act(t.text):m(t.text),M(e,typeof nxT=="function"?nxT(t.text):t.text)}')
    # comandos de voz em português que não eram reconhecidos ("voz desligada", "ativar a voz"...)
    for old, new in (('"sem voz","desliga a voz"', '"sem voz","voz desligada","desligar voz","desativa a voz","desativar a voz","desliga a voz"'),
                     ('"com voz","liga a voz"', '"com voz","voz ligada","ligar voz","ativa a voz","ativar a voz","liga a voz"')):
        if html.count(old) != 2:
            raise SystemExit(f'mandy_ai: esperava 2 ocorrências de {old}')
        html = html.replace(old, new)
    # botões embaixo da resposta: conversa social (oi, tchau, nome, voz...) não ganha botões da tela atual
    once('const n=E.nextCtx||function(e){if(/Token Intelligence Score weighs/i.test(e))',
         'const n=E.nextCtx||function(e){if(window.NXSAY&&NXSAY.has(e)||/^(Hi\\b|Hello|Hey|Anytime|See you|I\'m Mandy|Voice o|Okay|Going back|We are already|I didn\'t)/.test(e))return{k:"network"};if(/Token Intelligence Score weighs/i.test(e))')
    # contexto e pose decididos pela frase original em inglês (E.en), não pela traduzida
    once('}(t),a=E.nextPose;E.nextCtx=null', '}(E.en||t),a=E.nextPose;E.nextCtx=null')
    once('return/fictional|demo data|not available|not reading/i.test(e)?5:e.length>130?10:12}(t,n)),',
         'return/fictional|demo data|not available|not reading/i.test(e)?5:e.length>130?10:12}(E.en||t,n)),E.en="",')
    # voz de reserva do navegador (quando o áudio gravado falha): seguia Oe.lang, que o motor local sempre põe em "en",
    # então lia o português com voz inglesa (sotaque inglês). Agora segue o idioma do site e prefere voz pt-BR.
    once('return n.find(e=>/google|natural|neural|premium/i.test(e.name))||n[0]||ke}catch(e){return ke}}(Oe.lang);',
         'return n.find(e=>/pt-br/i.test(e.lang.replace("_","-"))&&/google|natural|neural|premium|luciana|francisca/i.test(e.name))||n.find(e=>/pt-br/i.test(e.lang.replace("_","-")))||n.find(e=>/google|natural|neural|premium/i.test(e.name))||n[0]||ke}catch(e){return ke}}(typeof NXI!=="undefined"&&NXI.lang==="pt"?"pt-BR":Oe.lang);')
    return html
