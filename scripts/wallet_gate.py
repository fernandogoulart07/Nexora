"""Fase W (16/12/2026): conexão de wallet EVM no canto superior direito e acesso ao site por saldo de token.

Pedido do dono: "a direita mais no canto, o usuário conecta a wallet dele e tem que ter tokens para usar o site";
"inicialmente 1 USDC na Base para verificação, depois trocamos para o meu token lançado na Robinhood".

- Botão CONNECT WALLET / CONECTAR WALLET no fim do #topr (canto superior direito).
- Wallets: todas as EVM instaladas no navegador (EIP-6963: MetaMask, Rabby, Coinbase, OKX, Phantom…). No celular sem
  extensão: links para abrir o site dentro do app MetaMask / Coinbase / Trust. Com `wcProjectId` (grátis em
  cloud.reown.com) e o pacote em assets/ak/ (scripts/appkit/build.sh), o botão abre o AppKit da Reown: a janela com
  todas as wallets EVM e QR para celular (mesmo tipo da Virtuals), baixada só no 1º clique. Depois da conexão no AppKit,
  a assinatura e o saldo seguem no modal da NEXORA. Sem o pacote, fica a lista própria (wallets do navegador + apps).
- Fluxo: conectar → assinar uma mensagem (grátis, sem gas; prova que a wallet é da pessoa) → ler o saldo do token
  (RPC público da rede; se falhar, pela própria wallet, pedindo a troca para a rede certa).
- Sem acesso, clicar em qualquer parte do site abre a conexão (topo, intro e o modal ficam livres). Verificação salva no
  navegador por `sessionHours` e conferida de novo ao voltar (`nxw.v1`).
- ATENÇÃO: a trava roda só no navegador (dá para burlar). Quando houver servidor, conferir a assinatura (mensagem + assinatura
  ficam salvas em `nxw.v1`) e o saldo na API antes de liberar dados.
- Trocar para o token na Robinhood Chain: mudar só o CFG abaixo (chain id 4663, RPC, explorador e o contrato do token).
- Textos EN/PT no próprio JS (o i18n do site pula [data-noi18n]). Fonte legível: scripts/wallet_gate.js.
- Chave `wallet_gate` no features.py. Desligada, o botão e a trava somem.
"""
import json, os

CFG = {
    'token': {'symbol': 'USDC', 'address': '0x833589fCD6eDb6E08f4c7C32D29f6eB2b0aB2913', 'decimals': 6, 'min': 1},
    'chain': {'id': 8453, 'name': 'Base', 'explorer': 'https://basescan.org',
              'rpc': ['https://mainnet.base.org', 'https://base-rpc.publicnode.com', 'https://base.llamarpc.com'],
              'currency': {'name': 'Ether', 'symbol': 'ETH', 'decimals': 18}},
    # Project ID público da Reown (cloud.reown.com, enviado pelo dono em 16/12/2026). Com ele, o botão abre o AppKit
    # (janela com todas as wallets EVM + QR, como na Virtuals). Vazio = só a lista própria (wallets do navegador).
    'wcProjectId': os.environ.get('NEXORA_WC_PROJECT_ID', '4650bc45d0e2509749fdcaedf0c85bf8'),
    'sessionHours': 24,
    'gate': False,  # acesso livre temporário; True restaura a exigência de saldo
}

CSS = """/* ── NEXORA · Wallet gate ─────────────────────────────── */
#nxwb .dot{width:7px;height:7px;border-radius:50%;background:#5b6480;box-shadow:0 0 0 1px rgba(255,255,255,.12);transition:background .3s,box-shadow .3s}
#nxwb.on .dot{background:var(--acid);box-shadow:0 0 10px var(--acid)}
#nxwb.bad .dot{background:#ff5470;box-shadow:0 0 10px #ff5470}
#nxwb.need{border-color:rgba(143,163,255,.75);animation:nxwP 2.4s ease-in-out infinite}
#nxwb .tx{font-variant-numeric:tabular-nums}
#nxwb.ld{opacity:.7;pointer-events:none}
@keyframes nxwP{0%,100%{box-shadow:0 0 0 rgba(79,109,255,0)}50%{box-shadow:0 0 22px rgba(79,109,255,.55)}}
#nxw{position:fixed;inset:0;z-index:140;display:flex;align-items:center;justify-content:center;padding:16px;font-family:var(--f1);color:var(--ink)}
#nxw[hidden]{display:none}
#nxw .bd{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(20,30,90,.35),rgba(1,2,6,.86) 70%);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);animation:nxwF .25s ease}
#nxw .pn{position:relative;width:min(440px,100%);max-height:calc(100dvh - 32px);overflow:auto;background:linear-gradient(180deg,rgba(14,19,40,.96),rgba(4,6,14,.97));border:1px solid rgba(160,180,255,.28);box-shadow:0 0 0 1px rgba(255,255,255,.03) inset,0 30px 80px rgba(0,0,0,.6),0 0 60px rgba(36,69,255,.18);padding:22px 22px 16px;animation:nxwU .3s cubic-bezier(.2,.8,.2,1)}
#nxw .pn::before{content:"";position:absolute;left:0;right:0;top:0;height:1px;background:linear-gradient(90deg,transparent,var(--cob2),transparent)}
#nxw .hd{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
#nxw .hd small{display:block;font:400 11px/1 var(--f2);letter-spacing:.18em;color:var(--cob3)}
#nxw h2{margin:6px 0 0;font:500 26px/1.05 var(--f1);letter-spacing:.08em}
#nxw .x{width:36px;height:36px;flex:none;border:1px solid var(--line);background:transparent;color:var(--dim);font-size:20px;line-height:1;cursor:pointer}
#nxw .x:hover,#nxw .x:focus-visible{color:#fff;border-color:#fff;outline:0}
#nxw .st{display:grid;grid-template-columns:repeat(2,1fr);gap:4px;margin:16px 0 14px;padding:0;list-style:none;font:400 11px/1 var(--f2);letter-spacing:.12em;color:var(--dim)}
#nxw .st li{padding:8px 0 0;border-top:2px solid var(--line2);transition:color .3s,border-color .3s}
#nxw .st li.a{color:#fff;border-color:var(--cob2)}
#nxw .st li.d{color:var(--acid);border-color:var(--acid)}
#nxw .rq{margin:0 0 14px;font:400 15px/1.45 var(--f1);letter-spacing:.03em;color:var(--silver)}
#nxw .rq b{color:#fff;font-weight:500}
#nxw .ls{display:grid;gap:6px}
#nxw .w{display:flex;align-items:center;gap:12px;width:100%;min-height:48px;padding:8px 12px;border:1px solid var(--line2);background:rgba(255,255,255,.02);color:var(--ink);font:500 15px/1 var(--f1);letter-spacing:.1em;text-align:left;cursor:pointer;text-decoration:none;transition:border-color .2s,background .2s}
#nxw .w:hover,#nxw .w:focus-visible{border-color:var(--cob3);background:rgba(36,69,255,.14);outline:0}
#nxw .w img,#nxw .w .ic{width:28px;height:28px;flex:none;border-radius:6px;display:grid;place-items:center;background:rgba(143,163,255,.12);color:var(--cob3)}
#nxw .w .ic svg{width:18px;height:18px}
#nxw .w em{margin-left:auto;font:400 10px/1 var(--f2);letter-spacing:.14em;color:var(--dim);font-style:normal}
#nxw .gp{margin:12px 0 4px;font:400 10px/1 var(--f2);letter-spacing:.18em;color:var(--dim)}
#nxw .bz{display:flex;flex-direction:column;align-items:center;gap:14px;padding:22px 0 18px;text-align:center;font:400 15px/1.4 var(--f1);letter-spacing:.06em;color:var(--silver)}
#nxw .sp{width:42px;height:42px;border-radius:50%;border:2px solid var(--line2);border-top-color:var(--cob2);animation:nxwR .9s linear infinite}
#nxw .cd{border:1px solid var(--line2);background:rgba(255,255,255,.02);padding:12px 14px;display:grid;gap:8px;font:400 13px/1.3 var(--f2)}
#nxw .cd div{display:flex;justify-content:space-between;gap:10px}
#nxw .cd span{color:var(--dim)}
#nxw .cd b{font-weight:400;color:#fff;overflow-wrap:anywhere;text-align:right}
#nxw .ok{color:var(--acid)!important}
#nxw .no{color:#ff7088!important}
#nxw .ms{margin:12px 0 0;font:400 14px/1.45 var(--f1);letter-spacing:.03em;color:var(--silver)}
#nxw .ac{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}
#nxw .bt{flex:1 1 140px;min-height:44px;border:1px solid var(--line);background:transparent;color:var(--ink);font:500 14px/1 var(--f1);letter-spacing:.16em;cursor:pointer;text-decoration:none;display:flex;align-items:center;justify-content:center}
#nxw .bt.pr{background:linear-gradient(180deg,var(--cob2),var(--cob));border-color:var(--cob3);color:#fff;box-shadow:0 0 24px rgba(36,69,255,.35)}
#nxw .bt:hover,#nxw .bt:focus-visible{border-color:#fff;outline:0}
#nxw .ft{margin-top:14px;padding-top:12px;border-top:1px solid var(--line2);font:400 10px/1.5 var(--f2);letter-spacing:.12em;color:var(--dim);text-align:center}
#nxw[data-v=lock] .pn,#nxw[data-v=ok] .pn,#nxw[data-v=low] .pn{width:min(520px,100%);padding:28px 28px 18px}
#nxw[data-v=lock] .st,#nxw[data-v=lock] .rq,#nxw[data-v=ok] .rq,#nxw[data-v=low] .rq{display:none}
#nxw[data-v=lock] h2,#nxw[data-v=ok] h2,#nxw[data-v=low] h2{font-size:clamp(30px,6vw,40px);letter-spacing:.06em}
#nxw[data-v=ok] h2{color:var(--acid);text-shadow:0 0 24px rgba(180,255,58,.35)}
#nxw[data-v=low] h2{color:#ff7088}
#nxw .hero{display:flex;flex-direction:column;align-items:center;text-align:center;gap:14px;margin:18px 0 16px}
#nxw .lki{width:72px;height:72px;border-radius:50%;display:grid;place-items:center;color:var(--cob3);border:1px solid rgba(143,163,255,.45);background:radial-gradient(circle,rgba(36,69,255,.28),rgba(36,69,255,0) 70%);box-shadow:0 0 40px rgba(36,69,255,.3)}
#nxw .lki svg{width:34px;height:34px}
#nxw .lki.ok{color:var(--acid);border-color:rgba(180,255,58,.5);background:radial-gradient(circle,rgba(180,255,58,.18),rgba(180,255,58,0) 70%);box-shadow:0 0 40px rgba(180,255,58,.25)}
#nxw .lki.no{color:#ff7088;border-color:rgba(255,112,136,.5);background:radial-gradient(circle,rgba(255,84,112,.18),rgba(255,84,112,0) 70%);box-shadow:0 0 40px rgba(255,84,112,.22)}
#nxw .big{margin:0;font:400 clamp(20px,4.6vw,25px)/1.3 var(--f1);letter-spacing:.02em;color:var(--ink)}
#nxw .big b{color:#fff;font-weight:600;white-space:nowrap}
#nxw[data-v=ok] .big b{color:var(--acid)}
#nxw .sm{margin:0 0 10px;font:400 15px/1.45 var(--f1);letter-spacing:.03em;color:var(--dim)}
#nxw .sm.c{text-align:center;margin-top:8px}
#nxw .cpu{width:100%;margin-top:8px;min-height:44px;padding:0 10px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--ink);font:400 16px var(--f2)}
/* botão sempre pequeno (ícone + bolinha); o texto aparece só ao passar o mouse no computador */
#nxwb .tx{display:inline-block;max-width:0;overflow:hidden;white-space:nowrap;opacity:0;transition:max-width .35s ease,opacity .25s}
#nxwb{gap:0}
@media (hover:hover){#nxwb:hover .tx,#nxwb:focus-visible .tx{max-width:240px;opacity:1;margin-left:8px}}
#nxwb .dot{margin-right:8px}
#nxwb.fl{animation:nxwFl 1.2s ease 2}
#nxwb.on.fl{--fc:rgba(180,255,58,.6)}#nxwb.bad.fl{--fc:rgba(255,84,112,.6)}
@keyframes nxwFl{50%{box-shadow:0 0 0 4px var(--fc,rgba(79,109,255,.5)),0 0 26px var(--fc,rgba(79,109,255,.5))}}
#nxwp{position:fixed;z-index:145;background:linear-gradient(180deg,rgba(14,19,40,.97),rgba(4,6,14,.98));border:1px solid rgba(160,180,255,.3);box-shadow:0 18px 50px rgba(0,0,0,.55),0 0 40px rgba(36,69,255,.15);padding:12px;font-family:var(--f1);color:var(--ink);animation:nxwU .2s ease}
#nxwp[hidden]{display:none}
#nxwp .ph{display:flex;align-items:center;gap:8px;margin-bottom:10px;font:500 14px/1 var(--f1);letter-spacing:.14em}
#nxwp .ph i{width:8px;height:8px;border-radius:50%;background:var(--acid);box-shadow:0 0 10px var(--acid)}
#nxwp.no .ph i{background:#ff5470;box-shadow:0 0 10px #ff5470}
#nxwp.ok .ph b{color:var(--acid);font-weight:500}#nxwp.no .ph b{color:#ff7088;font-weight:500}
#nxwp .px{margin-left:auto;width:28px;height:28px;border:1px solid var(--line2);background:none;color:var(--dim);font-size:16px;cursor:pointer}
#nxwp .cd{border:1px solid var(--line2);background:rgba(255,255,255,.02);padding:10px 12px;display:grid;gap:6px;font:400 12px/1.3 var(--f2)}
#nxwp .cd div{display:flex;justify-content:space-between;gap:10px}#nxwp .cd span{color:var(--dim)}#nxwp .cd b{font-weight:400;color:#fff}
#nxwp .ok{color:var(--acid)!important}#nxwp .no{color:#ff7088!important}
#nxwp .pm{margin:8px 0 0;font:400 13px/1.4 var(--f1);color:var(--silver)}#nxwp .pm b{color:#fff}
#nxwp .pa{display:flex;gap:6px;margin-top:10px}
#nxwp .pa button{flex:1;min-height:38px;border:1px solid var(--line);background:transparent;color:var(--ink);font:500 12px/1 var(--f1);letter-spacing:.14em;cursor:pointer}
#nxwp .pa button:hover,#nxwp .pa button:focus-visible{border-color:#fff;outline:0}
#nxwp .pa button:disabled{opacity:.6}
/* ROADMAP com brilho de notificação (videogame) até o 1º clique depois do acesso liberado */
#menu .mi.rm.nxglow{position:relative;color:#fff;animation:nxwRm 1.6s ease-in-out infinite;border-radius:2px}
#menu .mi.rm.nxglow::after{content:"!";position:absolute;right:10px;top:50%;width:18px;height:18px;margin-top:-9px;border-radius:50%;display:grid;place-items:center;font:600 12px/1 var(--f1);color:#030409;background:#ffd36a;box-shadow:0 0 12px #ffd36a;animation:nxwRmB 1.6s ease-in-out infinite}
@keyframes nxwRm{0%,100%{box-shadow:inset 0 0 0 1px rgba(255,211,106,.35),0 0 0 rgba(255,211,106,0);text-shadow:0 0 0 rgba(255,211,106,0)}50%{box-shadow:inset 0 0 0 1px rgba(255,211,106,.9),0 0 22px rgba(255,211,106,.45);text-shadow:0 0 10px rgba(255,211,106,.8)}}
@keyframes nxwRmB{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-3px) scale(1.12)}}
@media (prefers-reduced-motion:reduce){#menu .mi.rm.nxglow,#menu .mi.rm.nxglow::after{animation:none}#menu .mi.rm.nxglow{box-shadow:inset 0 0 0 1px rgba(255,211,106,.8)}}
@keyframes nxwF{from{opacity:0}}@keyframes nxwU{from{opacity:0;transform:translateY(12px) scale(.98)}}@keyframes nxwR{to{transform:rotate(1turn)}}
@media (max-width:520px){#nxwb:not(.row){position:fixed;top:54px;right:12px;z-index:60}.cab-sc #nxwb{opacity:0;pointer-events:none}}
#nxwb.row{margin-left:auto;height:30px;padding:0 10px;font-size:11px;letter-spacing:.12em}
#nxwb.row svg{width:14px;height:14px}
@media (prefers-reduced-motion:reduce){#nxwb.need,#nxw .bd,#nxw .pn,#nxw .sp{animation:none}}"""

MODAL = """<div id="nxw" hidden role="dialog" aria-modal="true" aria-labelledby="nxw-t" data-noi18n><div class="bd" data-x></div><div class="pn"><div class="hd"><div><small id="nxw-k"></small><h2 id="nxw-t"></h2></div><button class="x" type="button" data-x>×</button></div><ol class="st"><li></li><li></li></ol><p class="rq" id="nxw-rq"></p><div id="nxw-b"></div><div class="ft" id="nxw-f"></div></div></div>"""

BTN = (' <button class="tbtn need" id="nxwb" type="button" aria-haspopup="dialog" aria-pressed="false" data-noi18n>'
       '<span class="dot"></span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3" y="6" '
       'width="18" height="13" rx="2"/><path d="M16 12.5h2M3 9h15V6"/></svg><span class="tx">CONNECT WALLET</span></button>')

ANCHOR = '<span class="lbl">SOUND : ON</span></button></div><header id="hud">'


def apply(s):
    if s.count(ANCHOR) != 1:
        raise SystemExit('wallet_gate: ponto de inserção do botão (#topr) não encontrado/ambíguo')
    if s.count('</body>') != 1:
        raise SystemExit('wallet_gate: </body> não encontrado/ambíguo')
    t = CFG['token']
    assert t['address'].startswith('0x') and len(t['address']) == 42 and t['min'] > 0, 'wallet_gate: CFG do token inválido'
    js = open(os.path.join(os.path.dirname(__file__), 'wallet_gate.js'), encoding='utf-8').read()
    cfg = dict(CFG)
    akd = os.path.join(os.path.dirname(__file__), '..', 'assets', 'ak')
    ent = sorted(f for f in os.listdir(akd) if f.startswith('ak-') and f.endswith('.js')) if os.path.isdir(akd) else []
    if len(ent) > 1:
        raise SystemExit(f'wallet_gate: mais de um pacote do AppKit em assets/ak: {ent} (apague a pasta e gere de novo)')
    cfg['ak'] = f'assets/ak/{ent[0]}' if ent and cfg['wcProjectId'] else ''
    js = js.replace('__NXW_CFG__', json.dumps(cfg, separators=(',', ':')))
    s = s.replace(ANCHOR, ANCHOR.replace('</button></div>', '</button>' + BTN + '</div>'))
    s = s.replace('</head>', '<style id="nxw-css">' + CSS + '</style></head>', 1)
    return s.replace('</body>', MODAL + '<script id="nxw-js">' + js + '</script></body>')
