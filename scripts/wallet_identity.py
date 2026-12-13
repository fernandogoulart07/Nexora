"""Identidade global das carteiras e integração com o FOMO (pedido do dono em 13/12/2026: "NEXORA — GLOBAL WALLET IDENTITY &
FOMO INTEGRATION").

O que faz (chave 'identidade_wallets' em scripts/features.py; DESLIGADA até o dono aprovar a prévia e o FOMO autorizar a marca):
- uma fonte só de metadados: data/wallet_identities.json (evidências verificadas) passa pelo MESMO classificador dos agentes
  (risk-intelligence/wallet-labels.mjs, walletIdentity) e pela convergência (risk-intelligence/convergence.mjs), via
  scripts/identity_pack.mjs; o resultado vira o índice NXID embutido no site (pequeno) e um arquivo de detalhes
  (assets/identity.<hash>.json) baixado só quando um perfil abre;
- etiquetas cumulativas SMART MONEY (verde-lima), WHALE (azul-cobalto), INFLUENCER (violeta) e FOMO (perfil verificado),
  com validade: a etiqueta some sozinha quando a evidência passa de 24 h (política);
- um componente só (scripts/wallet_identity.js) usado em: ranking da página inicial (rosto + @ + filtros cumulativos e
  busca), Bubble Map (anéis concêntricos, foto dentro da esfera e selo do FOMO; simplifica com pouco zoom), painel e seção
  da carteira (perfil completo, ABRIR PERFIL NO FOMO em destaque, links verificados), painel e seção do token
  (convergência de influencers com os 6 indicadores e a trava de segurança), tabela de carteiras do token, terminal da
  Mandy (cartões embaixo das respostas + 7 perguntas novas em inglês e português), mapa do terminal (anéis e foto),
  NEXORA CABALS (faixa no registro da carteira) e dica do mapa do terminal;
- modo demonstração (NEXORA_IDENTITY_DEMO=1, só para prévia): identidades fictícias, avatares abstratos gerados aqui,
  marcadas DEMO em todo lugar, sem nenhum link inventado (os botões mostram um aviso). Nunca publicar um build de demo.

Sem identidade verificada (hoje: nenhuma), o site fica igual, exceto a barra de filtros (com zero onde não há dado).
Aplicado pelo scripts/build_site.py depois da NEXORA FM e antes do i18n_site.
"""
import hashlib
import json
import os
import random
import re
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.environ.get('NEXORA_DATA', os.path.join(ROOT, 'data'))
CFG = json.load(open(os.path.join(ROOT, 'risk-intelligence', 'identity-config.json')))
MARK = '/*nx-id*/'
DEMO = os.environ.get('NEXORA_IDENTITY_DEMO') == '1'
BITS = {'SMART_MONEY': 1, 'WHALE': 2, 'INFLUENCER': 4, 'FOMO': 8}

CSS = (MARK +
       ':root{--nxsm:#b4ff3a;--nxwh:#3d6bff;--nxin:#a970ff;--nxfo:#eaedff;--nxfobg:#0b091f}'
       # etiquetas
       '.nxid-ch{display:inline-flex;flex-wrap:wrap;gap:5px;vertical-align:middle}'
       '.nxid-ch i{font:500 9px/1 var(--f2);font-style:normal;letter-spacing:.14em;padding:4px 6px 3px;border-radius:2px;border:1px solid;white-space:nowrap;display:inline-flex;align-items:center;gap:4px}'
       '.nxid-ch.s i{font-size:8px;padding:3px 5px 2px}'
       '.nxid-ch .sm{color:#d4ff8f;border-color:rgba(180,255,58,.6);background:rgba(180,255,58,.1);box-shadow:0 0 12px rgba(180,255,58,.12)}'
       '.nxid-ch .wh{color:#aebfff;border-color:rgba(61,107,255,.75);background:rgba(61,107,255,.16)}'
       '.nxid-ch .in{color:#dcc6ff;border-color:rgba(169,112,255,.7);background:rgba(169,112,255,.14)}'
       '.nxid-ch .fo{color:var(--nxfo);border-color:rgba(234,237,255,.45);background:var(--nxfobg)}.nxid-ch .fo img{border-radius:3px}'
       '.nxid-ch .dm{color:#ffd8ac;border-color:rgba(255,214,166,.6);border-style:dashed;background:none}'
       # foto (protagonista), anel conforme as etiquetas, selo do FOMO
       '.nxid-ph{position:relative;display:inline-grid;place-items:center;flex:none;border-radius:50%;width:44px;height:44px;'
       'background:radial-gradient(circle at 35% 30%,#2a3a8f,#0a0d24 75%);box-shadow:0 0 0 1.5px rgba(201,212,255,.35)}'
       '.nxid-ph>b{font:500 18px/1 var(--f1);color:#c9d4ff}.nxid-ph .av{position:absolute;inset:0;width:100%;height:100%;border-radius:50%;object-fit:cover}'
       '.nxid-ph.r-sm{box-shadow:0 0 0 2px var(--nxsm)}.nxid-ph.r-wh{box-shadow:0 0 0 2px var(--nxwh)}.nxid-ph.r-in{box-shadow:0 0 0 2px var(--nxin)}'
       '.nxid-ph.r-sm.r-wh{box-shadow:0 0 0 2px var(--nxsm),0 0 0 4.5px var(--nxwh)}.nxid-ph.r-sm.r-in{box-shadow:0 0 0 2px var(--nxsm),0 0 0 4.5px var(--nxin)}'
       '.nxid-ph.r-wh.r-in{box-shadow:0 0 0 2px var(--nxwh),0 0 0 4.5px var(--nxin)}.nxid-ph.r-sm.r-wh.r-in{box-shadow:0 0 0 2px var(--nxsm),0 0 0 4.5px var(--nxwh),0 0 0 7px var(--nxin)}'
       '.nxid-ph .fo{position:absolute;right:-5px;bottom:-5px;width:42%;height:42%;min-width:12px;min-height:12px;border-radius:24%;box-shadow:0 0 0 2px #05071a,0 2px 8px rgba(0,0,0,.6)}'
       # na foto pequena da tabela, um anel só (a etiqueta mais importante: smart money > baleia > influencer)
       '.nxid-ph.xs{width:26px;height:26px}.nxid-ph.xs>b{font-size:11px}.nxid-ph.xs .fo{right:-5px;bottom:-5px;min-width:12px;min-height:12px}'
       '.nxid-ph.xs.r-in{box-shadow:0 0 0 1.5px var(--nxin)}.nxid-ph.xs.r-wh{box-shadow:0 0 0 1.5px var(--nxwh)}.nxid-ph.xs.r-sm{box-shadow:0 0 0 1.5px var(--nxsm)}'
       '.nxid-ph.sm{width:30px;height:30px}.nxid-ph.md{width:58px;height:58px}.nxid-ph.lg{width:64px;height:64px}.nxid-ph.xl{width:104px;height:104px}.nxid-ph.xl>b{font-size:40px}'
       # linha da tabela
       '.nxid-mini{display:inline-flex;align-items:center;gap:6px;margin:-5px 0 -5px 8px;vertical-align:middle;max-width:100%}'
       '.nxid-mini b{font:500 11px/1 var(--f2);letter-spacing:.04em;color:#f0eaff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:110px}'
       '.nxid-mini .dots{display:inline-flex;gap:3px}.nxid-mini .dots i{width:7px;height:7px;border-radius:50%;border:1.5px solid}'
       '.nxid-mini .dots .sm{border-color:var(--nxsm);background:rgba(180,255,58,.3)}.nxid-mini .dots .wh{border-color:var(--nxwh);background:rgba(61,107,255,.35)}'
       '.nxid-mini .dots .in{border-color:var(--nxin);background:rgba(169,112,255,.3)}.nxid-mini em{font:normal 7.5px var(--f2);letter-spacing:.14em;color:#ffd8ac}'
       # botão do FOMO: destaque, identidade do FOMO (fundo quase preto, lilás) sem copiar o visual deles
       # botão do FOMO: o destaque da integração social. Cores do FOMO (#0B091F, lilás #EAEDFF/#CBD0EB), cantos arredondados
       # como os do app, brilho lilás; no hover sobe 1 px e um reflexo atravessa o botão (0,7 s). A versão grande leva o nome "fomo".
       '.nxid-fob{display:inline-flex;align-items:center;gap:9px;font:500 11px/1 var(--f2);letter-spacing:.16em;color:#f4f5ff;'
       'background:radial-gradient(120% 160% at 0% 0%,rgba(234,237,255,.17),transparent 55%),linear-gradient(135deg,#1d1846,#0b091f 60%,#161036);'
       'border:1px solid rgba(234,237,255,.55);border-radius:10px;padding:9px 14px 9px 9px;text-decoration:none;cursor:pointer;position:relative;overflow:hidden;'
       'box-shadow:0 0 0 1px rgba(11,9,31,.9),0 8px 24px -8px rgba(150,140,255,.6);transition:transform .2s,box-shadow .25s,border-color .25s}'
       '.nxid-fob::after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(105deg,transparent 35%,rgba(234,237,255,.24) 50%,transparent 65%);transform:translateX(-120%)}'
       '.nxid-fob:hover::after,.nxid-fob:focus-visible::after{transform:translateX(120%);transition:transform .7s cubic-bezier(.2,.7,.2,1)}'
       '.nxid-fob img{border-radius:5px;flex:none;box-shadow:0 0 0 1px rgba(234,237,255,.25)}.nxid-fob em{font-style:normal;opacity:.8;transition:transform .2s}.nxid-fob small{font-size:8px;letter-spacing:.14em;color:#ffd8ac;margin-left:2px}'
       '.nxid-fob:hover,.nxid-fob:focus-visible{transform:translateY(-1px);border-color:#fff;outline:none;box-shadow:0 0 0 1px #eaedff,0 12px 32px -8px rgba(160,150,255,.75)}'
       '.nxid-fob:hover em{transform:translate(2px,-2px)}'
       '.nxid-fob .tx{display:flex;flex-direction:column;align-items:flex-start;gap:6px}.nxid-fob .tx svg{display:block;width:54px;height:auto}'
       '.nxid-fob.lg,.nxid-fob.wm{gap:12px;border-radius:14px;padding:10px 18px 10px 10px}.nxid-fob.lg{font-size:12px}.nxid-fob.lg img,.nxid-fob.wm img{width:38px;height:38px;border-radius:11px}'
       '.nxid-fob.lg .tx svg{width:64px}.nxid-fob.lg em{font-size:15px;margin-left:4px}'
       '.nxid-fob.sm{font-size:9.5px;padding:7px 10px 7px 7px;gap:7px;border-radius:8px}.nxid-fob.sm img{width:15px;height:15px;border-radius:4px}'
       # foto e @ que abrem o perfil (link de verdade; na demonstração, botão que explica)
       '.nxid-mini .pf,.nxid-card .pl,.nxid-card .hn,.nxid-side .pl,.nxid-side .hn,.nxid-hd .pl,.nxid-hd .hn,.nxid-mts .pl,.nxid-mts .hn{font:inherit;color:inherit;background:none;border:0;padding:0;text-decoration:none}'
       '.nxid-mini .pf{display:inline-flex;align-items:center;gap:6px;cursor:default;border-radius:14px}a.pf,button.pf,a.pl,button.pl,a.hn,button.hn{cursor:pointer}'
       '.nxid-mini a.pf:hover b,.nxid-mini button.pf:hover b,a.hn:hover,button.hn:hover{text-decoration:underline;text-underline-offset:3px}'
       '.nxid-mini .pf:hover .nxid-ph{transform:scale(1.1)}.nxid-mini .nxid-ph{transition:transform .2s}'
       '.nxid-join{display:flex;flex-direction:column;gap:4px;max-width:300px}.nxid-jb{font:400 9.5px/1.2 var(--f2);letter-spacing:.14em;color:#c9d4ff;text-decoration:none;'
       'border:1px dashed rgba(234,237,255,.35);padding:7px 10px;border-radius:2px;align-self:flex-start}.nxid-jb:hover{color:#fff;border-color:#eaedff}'
       '.nxid-join small{font:9px/1.4 var(--f2);color:rgba(170,186,230,.75);letter-spacing:.03em}'
       '.nxid-lk{display:inline-block;font:400 9.5px/1 var(--f2);letter-spacing:.14em;color:#c9d4ff;border:1px solid rgba(143,163,255,.35);background:rgba(79,109,255,.08);'
       'padding:6px 8px;border-radius:2px;text-decoration:none;cursor:pointer}.nxid-lk:hover{color:#fff;border-color:#c9d4ff}.nxid-lk small{color:#ffd8ac;font-size:7.5px}'
       '.nxid-lk.s{font-size:8.5px;padding:5px 7px}'
       '.nxid-gb{font:400 9.5px/1 var(--f2);letter-spacing:.14em;color:#c9d4ff;background:rgba(79,109,255,.12);border:1px solid rgba(143,163,255,.45);padding:7px 10px;border-radius:2px;cursor:pointer}'
       '.nxid-gb:hover{background:rgba(79,109,255,.3);color:#fff}'
       # cartão compacto
       '.nxid-cards{display:grid;gap:8px;margin:12px 0 4px}.nxid-cards.mt{margin:10px 0 2px}'
       # no terminal da Mandy: cartões compactos e a lista rola sozinha, para a resposta continuar à vista
       '.nxid-cards.mt{max-height:min(26vh,230px);overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;padding-right:3px}'
       '.nxid-cards.mt .nxid-card{padding:8px 10px;gap:10px}.nxid-cards.mt .nxid-ph.md{width:40px;height:40px}.nxid-cards.mt .nxid-ph.md>b{font-size:15px}'
       '.nxid-cards.mt .hn{font-size:13.5px}.nxid-cards.mt .ac{margin-top:6px;gap:4px}.nxid-cards.mt .nxid-kv{margin-top:3px}'
       '.nxid-cards.mt .nxid-fob.sm{padding:6px 8px 6px 6px;font-size:9px;letter-spacing:.12em}.nxid-cards.mt .nxid-gb{padding:6px 8px;font-size:9px}'
       '.nxid-card{display:flex;gap:12px;align-items:flex-start;padding:10px 12px;border:1px solid rgba(143,163,255,.25);border-radius:3px;'
       'background:linear-gradient(135deg,rgba(18,22,52,.85),rgba(6,8,20,.9));transition:border-color .25s,transform .25s}'
       '.nxid-card.fo{border-color:rgba(234,237,255,.3);background:radial-gradient(ellipse 60% 90% at 0% 0%,rgba(150,140,255,.14),transparent 70%),linear-gradient(135deg,rgba(18,16,48,.92),rgba(6,6,18,.94))}'
       '.nxid-card:hover{border-color:rgba(234,237,255,.55);transform:translateY(-1px)}.nxid-card .pl{display:block;border-radius:50%;flex:none}'
       '.nxid-card .pl:hover .nxid-ph{transform:scale(1.05)}.nxid-card .nxid-ph{transition:transform .25s}.nxid-card .bd{min-width:0;flex:1}'
       '.nxid-card .nm{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px}.nxid-card .hn{font:500 15px/1.1 var(--f1);letter-spacing:.04em;color:#fff;text-decoration:none}'
       '.nxid-card a.hn:hover{text-decoration:underline}.nxid-card .nxid-kv{margin-top:5px;font:10px/1.5 var(--f2);letter-spacing:.08em;color:rgba(201,212,255,.8)}.nxid-card .nxid-kv b{color:#fff;font-weight:500}'
       '.nxid-card .ac{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}'
       # painel lateral (WALLET PROFILE)
       '.nxid-side{margin:4px 0 12px;padding:10px;border:1px solid rgba(234,237,255,.2);border-radius:3px;background:rgba(11,9,31,.55)}'
       '.nxid-side .tp{display:flex;gap:12px;align-items:center;margin-bottom:8px}.nxid-side .nxid-ch{display:flex;flex-wrap:wrap;gap:4px}'
       '.nxid-side .k{display:block;font:9px var(--f2);letter-spacing:.2em;color:rgba(170,186,230,.75)}.nxid-side .hn{display:block;font:500 17px/1.2 var(--f1);color:#fff;margin:2px 0 5px;letter-spacing:.04em}'
       '.nxid-side .nxid-fob{margin-top:10px;width:100%;box-sizing:border-box;white-space:nowrap;font-size:9.5px;letter-spacing:.1em}.nxid-side .nxid-fob em{margin-left:auto}'
       # painel da direita do terminal da Mandy
       '.nxid-mts{margin:8px 0 12px;padding:9px 10px;border:1px solid rgba(234,237,255,.2);border-radius:10px;background:rgba(11,9,31,.55)}'
       '.nxid-mts .tp{display:flex;gap:15px;align-items:center}.nxid-mts .bd{display:flex;flex-direction:column;gap:5px;min-width:0}'
       '.nxid-mts .hn{font:500 16px/1.1 var(--f1);letter-spacing:.04em;color:#fff}.nxid-mts .nxid-fob{margin-top:9px;width:100%;box-sizing:border-box}.nxid-mts .nxid-fob em{margin-left:auto}'
       '.nxid-tside{margin-top:10px}.nxid-tside .fc{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px}.nxid-face{background:none;border:0;padding:3px;cursor:pointer;border-radius:50%}'
       '.nxid-face:hover .nxid-ph{transform:scale(1.08)}.nxid-face .nxid-ph{transition:transform .2s}.nxid-tside .pl{display:flex;flex-wrap:wrap;gap:4px}'
       # indicadores
       '.nxid-ind{display:inline-block;font:500 8.5px/1 var(--f2);letter-spacing:.14em;padding:5px 7px 4px;border-radius:2px;border:1px solid;margin:0 4px 4px 0}'
       '.nxid-ind.on{color:#d4ff8f;border-color:rgba(180,255,58,.55);background:rgba(180,255,58,.1)}'
       '.nxid-ind.off{color:rgba(201,212,255,.55);border-color:rgba(143,163,255,.3);border-style:dashed;text-decoration:line-through}'
       '.nxid-ind.rk{color:#ffb3a6;border-color:rgba(255,120,100,.55);background:rgba(255,90,70,.1)}'
       '.nxid-st{display:inline-block;font:500 9.5px/1 var(--f2);letter-spacing:.16em;padding:6px 8px;border:1px solid;border-radius:2px;margin-bottom:8px}'
       '.nxid-st.approved{color:#d4ff8f;border-color:rgba(180,255,58,.6)}.nxid-st.quarantine{color:#ffd8ac;border-color:rgba(255,214,166,.6)}'
       '.nxid-st.rejected{color:#ffb3a6;border-color:rgba(255,120,100,.6)}.nxid-st.unknown{color:#c9d4ff;border-color:rgba(143,163,255,.45)}'
       '.nxid-cvh .supr{margin-top:6px}.nxid-cvh small{display:block;font:9px var(--f2);letter-spacing:.16em;color:rgba(170,186,230,.75);margin-bottom:4px}'
       '.nxid-h4{margin:14px 0 2px;font:500 12px var(--f1);letter-spacing:.14em;color:#fff}'
       # seção do perfil
       '.nxid-hd{display:grid;grid-template-columns:auto 1fr auto;gap:20px;align-items:center}.nxid-hd .pl{display:block;border-radius:50%}'
       '.nxid-hd .pl:hover .nxid-ph{transform:scale(1.04)}.nxid-hd .nxid-ph{transition:transform .3s}'
       '.nxid-hd .dn{display:block;font:9.5px var(--f2);letter-spacing:.2em;color:rgba(170,186,230,.8)}'
       '.nxid-hd .hn{display:inline-block;font:500 28px/1.1 var(--f1);letter-spacing:.05em;color:#fff;text-decoration:none;margin:2px 12px 8px 0;vertical-align:middle}.nxid-hd a.hn:hover{text-decoration:underline}'
       '.nxid-hd .ad{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin-top:8px;font:10px var(--f2);letter-spacing:.1em;color:rgba(170,186,230,.8)}'
       '.nxid-hd .ad b{color:#fff;font-weight:500}.nxid-hd code{font:10.5px var(--f2);color:#e8ecff;overflow-wrap:anywhere}.nxid-hd .ad small{font-size:8px;color:#ffd8ac}'
       '.nxid-cp{font:inherit;font-size:9px;letter-spacing:.14em;color:#c9d4ff;background:none;border:1px solid rgba(143,163,255,.4);padding:3px 6px;border-radius:2px;cursor:pointer}'
       '.nxid-hd .cta{display:flex;flex-direction:column;gap:10px;align-items:flex-end}'
       '.nxid-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:16px 0 6px}'
       '.nxid-stats .stt{border:1px solid rgba(143,163,255,.18);padding:9px 10px;border-radius:2px;background:rgba(6,9,24,.5)}'
       '.nxid-stats .stt b{display:block;font:9px var(--f2);letter-spacing:.16em;color:rgba(170,186,230,.75)}.nxid-stats .stt span{display:block;margin-top:5px;font:500 17px/1.1 var(--f1);color:#fff}'
       '.nxid-stats .stt small{display:block;margin-top:3px;font:8.5px var(--f2);letter-spacing:.1em;color:rgba(170,186,230,.65)}.nxid-stats .nv{font:normal 9px var(--f2);letter-spacing:.14em;color:#ffd8ac}'
       '.nxid-cols{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:8px}.nxid-cols h4,.nxid-plat h4{font:500 12px var(--f1);letter-spacing:.14em;color:#fff;margin:6px 0}'
       '.nxid-tb td{padding:6px 8px;font-size:11px}.nxid-plat div{display:flex;flex-wrap:wrap;gap:6px}.nxid-plat{margin-top:10px}'
       '.nxid-load{height:40px;border-radius:2px;background:linear-gradient(90deg,rgba(143,163,255,.06),rgba(143,163,255,.14),rgba(143,163,255,.06));background-size:200% 100%;animation:nxidl 1.2s linear infinite}'
       '@keyframes nxidl{to{background-position:-200% 0}}'
       # filtros
       '.nxid-fbar{margin:0 0 10px}.nxid-fbar .row{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:7px}'
       '.nxid-fb{display:inline-flex;align-items:center;gap:5px;font:400 9px/1 var(--f2);letter-spacing:.13em;color:rgba(201,212,255,.82);background:rgba(6,9,24,.6);'
       'border:1px solid rgba(143,163,255,.28);padding:6px 7px;border-radius:2px;cursor:pointer;transition:border-color .2s,color .2s,background .2s}'
       '.nxid-fb b{font-weight:500;color:rgba(170,186,230,.7)}.nxid-fb:hover{color:#fff;border-color:rgba(201,212,255,.6)}.nxid-fb img{border-radius:2px}'
       '.nxid-fb.on{color:#fff;background:rgba(79,109,255,.22);border-color:#8fa3ff}.nxid-fb.on b{color:#fff}'
       '.nxid-fb.sm.on{border-color:var(--nxsm);background:rgba(180,255,58,.12)}.nxid-fb.wh.on{border-color:var(--nxwh);background:rgba(61,107,255,.22)}'
       '.nxid-fb.in.on{border-color:var(--nxin);background:rgba(169,112,255,.18)}.nxid-fb.fo.on{border-color:#eaedff;background:var(--nxfobg)}'
       '.nxid-q{width:100%;box-sizing:border-box;font:11px var(--f2);letter-spacing:.06em;color:#e8ecff;background:rgba(6,9,24,.6);border:1px solid rgba(143,163,255,.28);'
       'padding:7px 9px;border-radius:2px;outline:none}.nxid-q:focus{border-color:#8fa3ff}'
       '.nxid-empty{font:10.5px/1.5 var(--f2);color:rgba(201,212,255,.75);padding:12px 4px;margin:0}.nxid-empty b{color:#fff;font-weight:500;display:block}'
       '.nxid-ban{margin-top:7px;font:500 8.5px/1.4 var(--f2);letter-spacing:.14em;color:#ffd8ac;border:1px dashed rgba(255,214,166,.55);padding:6px 8px}'
       '#nxiddemo{position:fixed;left:12px;top:8px;z-index:9400;pointer-events:none;font:500 9.5px/1 var(--f2);letter-spacing:.16em;'
       'color:#1a1206;background:#ffd8ac;padding:6px 10px;border-radius:2px;box-shadow:0 6px 20px rgba(0,0,0,.5);white-space:nowrap}'
       '.mt-on #nxiddemo,.fm-on #nxiddemo,.cab-on #nxiddemo{left:50%;transform:translateX(-50%)}'
       '#nxidtoast{position:fixed;left:50%;bottom:40px;transform:translate(-50%,10px);z-index:9450;max-width:min(92vw,420px);font:11px/1.5 var(--f2);letter-spacing:.04em;'
       'color:#eaedff;background:var(--nxfobg);border:1px solid rgba(234,237,255,.45);padding:10px 14px;border-radius:3px;opacity:0;visibility:hidden;'
       'transition:opacity .2s,transform .2s,visibility 0s linear .2s}#nxidtoast.on{opacity:1;visibility:visible;transform:translate(-50%,0);transition-delay:0s}'
       '.nxid-strip{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:6px 0 4px}.nxid-strip .nxid-mini{margin-left:0}'
       '.nxid-tip{display:block;margin-top:4px}'
       # Bubble Map: anéis discretos e foto; com pouco zoom só os anéis (menos desenho)
       '#g .nxid-r{fill:none;stroke-width:1.6;vector-effect:non-scaling-stroke;pointer-events:none}#g .nxid-r.sm{stroke:var(--nxsm)}#g .nxid-r.wh{stroke:#4f78ff}#g .nxid-r.in{stroke:var(--nxin)}'
       '#g .nxid-av,#g .nxid-fo{pointer-events:none}#g[data-v=wallets]:not(.nxlbl) .nxid-av,#g[data-v=wallets]:not(.nxlbl) .nxid-fo{display:none}'
       '#g .node.nxid-n:has(.nxid-av) .addr,#g .node.nxid-n:has(.nxid-av) .sc{opacity:0}'
       '#g.nxid-f .node.wallet:not(.nxid-ok)>*{opacity:.13}#g.nxid-f .node.wallet.nxid-ok .body{stroke:#fff;stroke-width:1.4}'
       # traders do FOMO fora do Top 50, sorteados a cada visita e postos no meio das bolhas (TOP WALLETS); cartão ao tocar
       '#nxidfx{transition:opacity .35s,visibility 0s}#g:not([data-v=wallets]) #nxidfx{opacity:0;visibility:hidden;pointer-events:none;transition:opacity .2s,visibility 0s linear .2s}'
       '#nxidfx .nxfx{cursor:pointer;outline:0}#nxidfx .nxfx .glow{pointer-events:none}'
       '#g #nxidfx .nxfx.on .body,#g #nxidfx .nxfx:focus-visible .body{stroke:#fff;stroke-width:1.6;transform:scale(1.08)}'
       '#nxidfx .nxlb text{font:500 8px var(--f1);fill:#eef2ff;paint-order:stroke;stroke:rgba(3,5,16,.82);stroke-width:2px;stroke-linejoin:round}'
       '#nxidfx .nxlb .n2{font:6px var(--f2);letter-spacing:.12em}#g #nxidfx .nxlb .n2{fill:rgba(214,196,255,.95)}'
       '#g[data-v=wallets].nxlbl #nxidfx .nxlb,#g #nxidfx .nxfx:hover .nxlb,#g #nxidfx .nxfx.on .nxlb,#g #nxidfx .nxfx:focus-visible .nxlb{visibility:visible;opacity:1;transition-delay:0s}'
       '#g.nxid-f .nxfx:not(.nxid-ok)>*{opacity:.13}'
       '#nxidfxp{position:fixed;z-index:9300;width:340px;max-width:calc(100vw - 24px);padding:10px 12px 12px;border:1px solid rgba(214,196,255,.4);border-radius:6px;'
       'background:linear-gradient(180deg,#1a123a,#080716);box-shadow:0 18px 44px -12px rgba(0,0,0,.85),0 0 0 1px rgba(169,112,255,.18),0 0 34px -8px rgba(169,112,255,.55);'
       'opacity:0;visibility:hidden;transform:translateY(6px);transition:opacity .18s,transform .18s,visibility 0s linear .18s}'
       '#nxidfxp.on{opacity:1;visibility:visible;transform:none;transition-delay:0s}'
       '#nxidfxp .hd{display:flex;align-items:center;gap:7px;margin:0 0 8px;font:500 11px/1 var(--f1);letter-spacing:.16em;color:#efe6ff}#nxidfxp .hd img{border-radius:4px}'
       '#nxidfxp .hd .dm{font:500 7.5px/1 var(--f2);font-style:normal;letter-spacing:.14em;color:#ffd8ac;border:1px dashed rgba(255,214,166,.6);padding:2px 4px}'
       '#nxidfxp .x{margin-left:auto;width:28px;height:28px;border:1px solid rgba(234,237,255,.25);border-radius:50%;background:none;color:#eaedff;font-size:12px;cursor:pointer}'
       '#nxidfxp .x:hover,#nxidfxp .x:focus-visible{border-color:#fff;outline:0}'
       '#nxidfxp .nxid-card{margin:0}#nxidfxp .nt{margin:9px 0 0;font:400 8.5px/1.5 var(--f2);letter-spacing:.06em;color:rgba(201,212,255,.66)}'
       '#nxidfxp.nxsh{left:0;right:0;bottom:0;top:auto;width:auto;max-width:none;border-radius:12px 12px 0 0;padding:12px 14px calc(14px + env(safe-area-inset-bottom));transform:translateY(16px)}'
       '#nxidfxp.nxsh.on{transform:none}'
       '@media (max-width:760px){.nxid-hd{grid-template-columns:auto 1fr}.nxid-hd .cta{grid-column:1/-1;align-items:stretch}.nxid-hd .cta .nxid-fob{justify-content:center}'
       '.nxid-hd .hn{font-size:22px}.nxid-ph.xl{width:84px;height:84px}.nxid-cols{grid-template-columns:1fr}.nxid-mini b{max-width:80px}'
       '.nxid-card .nxid-fob.sm{flex:1 1 100%;justify-content:center;font-size:10px;padding:9px}#nxiddemo{font-size:7.5px;letter-spacing:.1em;left:6px;top:4px;padding:4px 7px}.nxid-cards.mt{display:flex;max-height:none;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;padding:0 0 4px}.nxid-cards.mt .nxid-card{flex:0 0 86%;box-sizing:border-box;scroll-snap-align:start}.nxid-cards.mt .nxid-card:only-child{flex-basis:100%}.nxid-cards.mt .nxid-fob.sm{flex:0 1 auto;padding:6px 8px 6px 6px;font-size:9px}}'
       '@media (prefers-reduced-motion:reduce){.nxid-fob,.nxid-card,.nxid-ph,.nxid-load,#nxidfxp{transition:none;animation:none}.nxid-fob::after{display:none}}')


def js_source():
    out = []
    for ln in open(os.path.join(HERE, 'wallet_identity.js'), encoding='utf-8').read().splitlines():
        s = ln.strip()
        if not s or s.startswith('//'):
            continue
        out.append(s)
    js = '\n'.join(out)
    if '</script' in js.lower():
        raise SystemExit('wallet_identity: o JS não pode conter </script>')
    return js


# ---------------------------------------------------------------- dados
def real_input():
    p = os.path.join(DATA, 'wallet_identities.json')
    d = json.load(open(p)) if os.path.exists(p) else {}
    q = os.path.join(DATA, 'identity_positions.json')   # feed de posições ao vivo (ainda não existe)
    pos = json.load(open(q)) if os.path.exists(q) else {}
    return {'records': d.get('records', []), 'positions': pos.get('positions', []), 'tokens': pos.get('tokens', {}),
            'mentions': pos.get('mentions', {})}


def cabal_addrs():
    out = []
    for f in ('nexora_cabals.json', 'nexora_cabals_robinhood.json', 'nexora_cabals_base.json'):
        p = os.path.join(DATA, f)
        if os.path.exists(p):
            for g in json.load(open(p)).get('groups', []):
                out += [m['address'] for m in g.get('members', []) if m.get('address')]
    return out


# identidades FICTÍCIAS para a prévia: presas a carteiras que de fato se ligam a $MCAT, $GM e $BLOB no snapshot
DEMO_PEOPLE = [
    # carteira, apelido, nome, etiquetas (SM/WH/IN/FO), seguidores, ROI, PnL, acerto, posições fechadas, carteira líquida
    ('w15', 'atlas', 'Atlas', 'SM IN FO', 48200, 312, 184000, .64, 41, None),
    ('w16', 'nova', 'Nova', 'IN FO', 12900, 145, 38200, .58, 27, None),
    ('w19', 'kraken', 'Kraken', 'WH IN FO', 87400, 96, 412000, .55, 63, 1420000),
    ('w20', 'vega', 'Vega', 'IN FO', 6100, 210, 22800, .61, 19, None),
    ('w27', 'vega', 'Vega', 'IN FO', 6100, 210, 22800, .61, 19, None),     # 2ª carteira da mesma pessoa
    ('w7', 'echo', 'Echo', 'IN', 3300, None, None, None, None, None),
    ('w12', 'rio', 'Rio', 'IN FO', 2100, 58, 4100, .52, 12, None),
    ('w38', None, None, 'SM WH', None, None, None, None, None, 640000),     # sem identidade pública: só etiquetas
    ('w1', None, None, 'SM', None, None, None, None, None, None),
    ('w2', None, None, 'WH', None, None, None, None, None, 2300000),
]
# traders do FOMO FICTÍCIOS fora do Top 50 (o site sorteia alguns a cada visita e põe no meio das bolhas). Os endereços são
# SINTÉTICOS (hash do apelido): não são carteiras de ninguém, para nenhuma pessoa real ficar ligada a um perfil inventado.
DEMO_FX = [
    # apelido, nome, etiquetas, rede, seguidores, ROI, PnL, acerto, posições fechadas, carteira líquida
    ('lumen', 'Lumen', 'SM FO', 'robinhood', 3400, 184, 26400, .6, 22, None),
    ('orbit', 'Orbit', 'IN FO', 'base', 21800, 72, 9100, .54, 31, None),
    ('sable', 'Sable', 'WH FO', 'robinhood', 5200, None, None, None, None, 820000),
    ('pixel', 'Pixel', 'FO', 'elysium', 900, 41, 1300, .5, 9, None),
    ('tundra', 'Tundra', 'SM WH FO', 'base', 7600, 233, 96000, .63, 38, 410000),
    ('mira', 'Mira', 'IN FO', 'robinhood', 64000, None, None, None, None, None),
    ('koi', 'Koi', 'FO', 'base', 1500, 118, 5400, .57, 14, None),
    ('zephyr', 'Zephyr', 'SM FO', 'elysium', 2700, 96, 12800, .59, 17, None),
]


def demo_fx_addr(handle):
    return '0x' + hashlib.sha1(('nexora-demo-fomo:' + handle).encode()).hexdigest()[:40]


# tons neutros: nada de lima, cobalto ou violeta (as cores das etiquetas)
PALETTE = [('#ff9b5c', '#8a2f3f'), ('#2ec4b6', '#14505c'), ('#ff6f91', '#6b2a5c'), ('#e8c07a', '#6a4a2a'), ('#9aa4b8', '#2f3648'), ('#ff8a3d', '#3a2a5c')]


def demo_input(ee, te, ne, now_ms):
    W = {w['id']: w for w in ee}
    T = {t['sym']: t for t in te}
    h = 3600e3
    recs = []
    people = [(W[wid]['net'], W[wid]['full'], *x) for wid, *x in DEMO_PEOPLE]
    people += [(net, demo_fx_addr(hd), hd, nm, labs, *x) for hd, nm, labs, net, *x in DEMO_FX]
    for chain, addr, handle, name, labs, fol, roi, pnl, win, cp, liq in people:
        L = labs.split()
        r = {'chain': chain, 'address': addr, 'demo': True}
        if 'SM' in L:
            r.update(wallet_quality_status='APPROVED', wallet_quality_verified_at_ms=now_ms - 2 * h)
        if 'WH' in L:
            r.update(portfolio_verified=True, portfolio_verified_at_ms=now_ms - 3 * h, liquid_portfolio_usd=liq)
        if handle:
            r.update(public_identity_verified=True, identity_verified_at_ms=now_ms - h, public_creator_verified='IN' in L,
                     public_followers=fol, followers_observed_at_ms=now_ms - h, followers_source='DEMO', trader_id='demo:' + handle,
                     display_name=name, fomo_handle='@' + handle, demo_fomo='FO' in L, demo_avatar=handle)
            if roi is not None:
                r['stats'] = {'verified': True, 'realized_roi_pct': roi, 'realized_pnl_usd': pnl, 'win_rate': win,
                              'closed_positions': cp, 'source': 'DEMO', 'observed_at_ms': now_ms - h}
        recs.append(r)
    mcat, gm, blob = T.get('$MCAT'), T.get('$GM'), T.get('$BLOB')
    P = []

    def add(tok, wid, status, usd, last_h, first_h, ev=None, **kw):
        if tok:
            P.append({'token': tok['full'], 'address': W[wid]['full'], 'position': dict(
                status=status, paid_net_buy_usd=usd, last_buy_ms=now_ms - last_h * h, first_buy_ms=now_ms - first_h * h,
                observed_at_ms=now_ms - 300e3, entry_valuation_usd=ev, last_swap_ms=now_ms - last_h * h, **kw)})
    add(mcat, 'w15', 'ACCUMULATING', 2400, .8, 5, 18000)
    add(mcat, 'w16', 'HOLDING', 900, 3, 9, 31000)
    add(mcat, 'w19', 'ACCUMULATING', 15800, .3, 2, 42000)
    add(mcat, 'w20', 'ACCUMULATING', 700, 1, 4, 26000)
    add(mcat, 'w27', 'HOLDING', 350, 2, 6, 24000)
    add(mcat, 'w38', 'ACCUMULATING', 5200, .5, 3, 22000)
    add(gm, 'w7', 'ACCUMULATING', 600, 1.5, 7, 90000)
    add(gm, 'w12', 'ACCUMULATING', 450, 2, 5, 95000)
    add(gm, 'w2', 'ACCUMULATING', 25000, .7, 30, 70000)
    add(blob, 'w16', 'EXITED', 0, 2, 40, 15000)
    add(blob, 'w21', 'ACCUMULATING', 800, 1, 3, 60000)
    obs_ok = dict(pair_address='0x' + '2' * 64, chain_id='robinhood', identity_verified=True, observed_at_ms=now_ms - 60e3,
                  valuation_usd=48000, valuation_type='fdv', liquidity_usd=14000, liquidity_loss_pct=0, drawdown_pct=18,
                  drop_15m_pct=3, sell_impact_pct=1.8, quote_size_usd=100, buy_sell_verified=True, independent_recent_buyers=5,
                  smart_money_net_buy_usd=7600, actual_swaps_verified=True, cabal_volume_share=.04, volume_24h_usd=61000,
                  volume_integrity_verified=True, entry_multiple=1.3, rug_confirmed=False, honeypot_confirmed=False,
                  abusive_mint_confirmed=False, abusive_tax_confirmed=False, wash_trading_confirmed=False,
                  fraudulent_identity_confirmed=False, permanent_block=False, deployer_risk=False, dangerous_admin=False,
                  insider_distribution=False, holder_concentration_risk=False, funding_cluster_risk=False,
                  liquidity_custody_risk=False, market_activity_risk=False)
    toks = {}
    if mcat:
        toks[mcat['full'].lower()] = {'observation': dict(obs_ok, token_address=mcat['full'])}
    if gm:   # sem a simulação de venda: quarentena
        toks[gm['full'].lower()] = {'observation': dict(obs_ok, token_address=gm['full'], honeypot_confirmed=None, buy_sell_verified=False)}
    if blob:  # queda de 92%: reprovado
        toks[blob['full'].lower()] = {'observation': dict(obs_ok, token_address=blob['full'], drawdown_pct=92)}
    ment = {gm['full'].lower(): [{'trader_id': 'demo:nova', 'observed_at_ms': now_ms - 2 * h}]} if gm else {}
    return {'records': recs, 'positions': P, 'tokens': toks, 'mentions': ment, 'cabal_extra': [W['w21']['full']]}


def run_pack(inp, now_ms):
    payload = dict(inp, now_ms=now_ms)
    payload.pop('cabal_extra', None)
    r = subprocess.run(['node', os.path.join(HERE, 'identity_pack.mjs')], input=json.dumps(payload), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('wallet_identity: identity_pack.mjs falhou:\n' + r.stderr[-2000:])
    return json.loads(r.stdout)


# ---------------------------------------------------------------- imagens
def _save_webp(im, out_dir, stem):
    import io
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=80, method=6)
    data = b.getvalue()
    name = f'{stem}.{hashlib.sha1(data).hexdigest()[:8]}.webp'
    os.makedirs(os.path.join(out_dir, 'assets', 'id'), exist_ok=True)
    with open(os.path.join(out_dir, 'assets', 'id', name), 'wb') as f:
        f.write(data)
    return 'assets/id/' + name


def fomo_logo(out_dir):
    from PIL import Image, ImageDraw
    im = Image.open(os.path.join(HERE, 'brand', 'fomo_symbol.png')).convert('RGBA').resize((96, 96), Image.LANCZOS)
    m = Image.new('L', (96 * 4, 96 * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 96 * 4 - 1, 96 * 4 - 1), radius=22 * 4, fill=255)
    im.putalpha(m.resize((96, 96), Image.LANCZOS))
    return _save_webp(im, out_dir, 'fomo')


def avatar_from_file(path, out_dir):
    from PIL import Image, ImageOps
    p = os.path.normpath(os.path.join(DATA, 'identity_avatars', path))
    if not p.startswith(os.path.join(DATA, 'identity_avatars')) or not os.path.exists(p):
        print('wallet_identity: avatar ausente', path)
        return None
    im = ImageOps.fit(Image.open(p).convert('RGB'), (128, 128), Image.LANCZOS)
    return _save_webp(im, out_dir, 'av')


def demo_avatar(handle, out_dir, idx=None):
    """avatar ABSTRATO (não é rosto de ninguém): gradiente, anéis e a inicial."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rnd = random.Random(handle)
    c0, c1 = PALETTE[(sum(map(ord, handle)) if idx is None else idx) % len(PALETTE)]
    S = 256
    hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    a, b = hexrgb(c0), hexrgb(c1)
    im = Image.new('RGB', (S, S))
    px = im.load()
    for y in range(S):
        for x in range(S):
            t = min(1, ((x - S * .3) ** 2 + (y - S * .25) ** 2) ** .5 / (S * 1.05))
            px[x, y] = tuple(int(a[i] * (1 - t) * .9 + b[i] * t * .55 + 8) for i in range(3))
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(5):
        r = rnd.randint(40, 150)
        cx, cy = rnd.randint(30, S - 30), rnd.randint(30, S - 30)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, rnd.randint(25, 60)), width=rnd.randint(2, 6))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    d = ImageDraw.Draw(im, 'RGBA')
    font = None
    for f in ('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f):
            font = ImageFont.truetype(f, 120)
            break
    ch = handle[0].upper()
    if font:
        bb = d.textbbox((0, 0), ch, font=font)
        d.text(((S - bb[2] - bb[0]) / 2, (S - bb[3] - bb[1]) / 2 - 6), ch, font=font, fill=(255, 255, 255, 235))
    return _save_webp(im.resize((128, 128), Image.LANCZOS), out_dir, 'demo-' + handle)


# ---------------------------------------------------------------- pacote do site
def build_pack(ee, te, ne, out_dir):
    now_ms = int(time.time() * 1000)
    inp = demo_input(ee, te, ne, now_ms) if DEMO else real_input()
    inp['cabal_addrs'] = cabal_addrs() + inp.get('cabal_extra', [])
    pk = run_pack(inp, now_ms)
    demo_recs = {r['address'].lower(): r for r in inp['records'] if r.get('demo')}
    keep = 14 * 86400 if DEMO else 0    # demo não expira na prévia; dados reais seguem a validade da política
    av_idx = {}
    logo = fomo_logo(out_dir)
    ix, det = {}, {}
    sym = {t['full'].lower(): t['sym'] for t in te if t.get('full')}
    for d in pk['ids']:
        a = d['address']
        if not a:
            continue
        bits = sum(BITS[x] for x in d['labels'])
        dr = demo_recs.get(a)
        if dr and dr.get('demo_fomo'):
            bits |= BITS['FOMO']     # DEMO: selo do FOMO sem URL (o botão só mostra o aviso); nunca em dados reais
        if not bits:
            continue
        until = [0, 0, 0, 0]
        for lab, j in (('SMART_MONEY', 0), ('WHALE', 1), ('INFLUENCER', 2), ('FOMO', 3)):
            t = d['label_until_ms'].get(lab)
            if t:
                until[j] = int(t / 1000)
        if keep:
            until = [int(now_ms / 1000) + keep if bits & (1 << j) else 0 for j in range(4)]
        av = None
        if dr and dr.get('demo_avatar'):
            av = demo_avatar(dr['demo_avatar'], out_dir, av_idx.setdefault(dr['demo_avatar'], len(av_idx)))
        elif d.get('avatar_file') and d['avatar_cache_allowed']:
            av = avatar_from_file(d['avatar_file'], out_dir)
        elif d.get('avatar_url'):
            av = d['avatar_url']
        links = [[l['platform'], l['url'], 1 if l['self_reported'] else 0] for l in d['links']]
        if dr and dr.get('demo_avatar') and bits & BITS['INFLUENCER']:
            links = [['x', '', 0], ['basedbot', '', 0], ['okx', '', 0]]    # DEMO: botões sem URL (só mostram o aviso)
        s = d['stats'] or {}
        e = {'l': bits, 'u': until, 'h': d['fomo_handle'] or (dr.get('fomo_handle') if dr else None), 'n': d['display_name'],
             'a': av, 't': d['trader_id'], 'c': d['chain'], 'f': d['fomo_profile_url'] or '',
             'r': s.get('realized_roi_pct'), 'x': 1 if d['high_roi'] else 0,
             'z': (int(now_ms / 1000) + keep if keep else int(pk['acc'][a] / 1000)) if a in pk['acc'] else 0, 'ln': links}
        ix[a] = {k: v for k, v in e.items() if v not in (None, '', [])}
        x = {'up': int(d['updated_at_ms'] / 1000) if d['updated_at_ms'] else None, 'ln': links}
        if d['stats']:
            x['st'] = {'roi': s.get('realized_roi_pct'), 'pnl': s.get('realized_pnl_usd'), 'win': s.get('win_rate'),
                       'cp': s.get('closed_positions'), 'src': s.get('source'), 'ts': int(s['observed_at_ms'] / 1000)}
        if d['followers']:
            f = d['followers']
            x['fl'] = {'n': f['count'], 'src': f['source'], 'ts': int(f['observed_at_ms'] / 1000)}
        x['src'] = [['DEMO · FICTIONAL', '']] if dr else [[z.get('name', ''), z.get('url', '')] for z in inp_sources(inp, a)]
        pos = [p for p in inp['positions'] if p['address'].lower() == a]
        if pos:
            x['hold'] = [[sym.get(p['token'].lower(), p['token'][:8]), p['position']['paid_net_buy_usd']] for p in pos
                         if p['position']['status'] in ('ACCUMULATING', 'HOLDING')]
            x['tr'] = [[int(p['position']['last_swap_ms'] / 1000), 'SELL' if p['position']['status'] in ('EXITED', 'DISTRIBUTING') else 'BUY',
                        sym.get(p['token'].lower(), p['token'][:8]), p['position']['paid_net_buy_usd']] for p in pos]
        det[a] = {k: v for k, v in x.items() if v not in (None, [], {})}
    cv = {}
    for k, c in pk['conv'].items():
        if not (c['counts']['independent_participants'] or c['risk_flags'] or c['token_status'] != 'UNKNOWN'):
            continue
        cv[k] = {'st': c['token_status'], 'i': c['indicators'], 's': [{'code': x['code']} for x in c['suppressed']], 'rf': c['risk_flags'],
                 'n': c['counts'], 'ov': c['overlap'], 'so': c['social_mentions_only'], 'tr': c['token_reasons'],
                 'b': [{'w': b['wallets'], 'l': b['labels'], 'usd': b['paid_net_buy_usd'], 'fb': int(b['first_buy_ms'] / 1000) if b['first_buy_ms'] else 0,
                        'ev': b['entry_valuation_usd']} for b in c['buyers']],
                 'sl': [s['wallets'] for s in c['sellers']],
                 'u': int(now_ms / 1000) + (keep or int(CFG['convergence']['max_position_age_hours'] * 3600))}
    det_url = None
    if det:
        raw = json.dumps(det, separators=(',', ':'), ensure_ascii=False).encode()
        det_url = f'assets/identity.{hashlib.sha1(raw).hexdigest()[:8]}.json'
        os.makedirs(os.path.join(out_dir, 'assets'), exist_ok=True)
        with open(os.path.join(out_dir, det_url), 'wb') as f:
            f.write(raw)
    # traders do FOMO fora do Top 50 (sorteados no site a cada visita): sem cabalas e uma carteira por pessoa;
    # quem já tem carteira no Top 50 com perfil do FOMO não entra de novo
    ee_a = {w['full'].lower() for w in ee if w.get('full')}
    cab = {a.lower() for a in inp['cabal_addrs']}
    seen = {e.get('t') or e.get('h') or a for a, e in ix.items() if a in ee_a and e['l'] & BITS['FOMO']}
    fx = []
    for a, e in ix.items():
        k = e.get('t') or e.get('h') or a
        if a in ee_a or a in cab or not e['l'] & BITS['FOMO'] or k in seen:
            continue
        seen.add(k)
        fx.append(a)
    ref = CFG['fomo']['referral']
    import fomo
    nx = {'on': 1, 'm': 'demo' if DEMO else 'real', 'wm': fomo.wordmark() if ix else '', 'g': int(now_ms / 1000), 'v': pk['policy_version'], 'ix': ix, 'cv': cv, 'det': det_url,
          'fx': fx, 'fn': int(CFG['fomo'].get('bubble_map_random', 5)),
          'logo': logo, 'ref': {'u': ref['url'], 'de': ref['disclosure_en'], 'dp': ref['disclosure_pt']} if ref['url'] and ref['permission_verified'] else None}
    return nx


def inp_sources(inp, a):
    for r in inp['records']:
        if r.get('address', '').lower() == a:
            return [s for s in r.get('sources', []) if isinstance(s, dict)]
    return []


def export_ai(nx, ee):
    """identidades VERIFICADAS (nunca as de demonstração) no resumo que a IA da Mandy recebe no servidor."""
    if nx['m'] != 'real' or not nx['ix']:
        return
    p = os.path.join(ROOT, 'api', '_mandy_data.json')
    d = json.load(open(p))
    W = {w['full'].lower(): w for w in ee}
    rows = ['VERIFIED IDENTITIES (labels expire; only these may be described as smart money, whale or influencer):']
    for a, e in nx['ix'].items():
        labs = [n for n, b in (('smart money', 1), ('whale', 2), ('influencer', 4), ('FOMO profile', 8)) if e['l'] & b]
        w = W.get(a)
        rows.append(f"[{w['id'] if w else a}] {e.get('h') or e.get('n') or a}: {', '.join(labs)}")
    d['text'] = d['text'].split('\nVERIFIED IDENTITIES')[0] + '\n' + '\n'.join(rows)
    json.dump(d, open(p, 'w'), ensure_ascii=False)
    open(p, 'a').write('\n')


# ---------------------------------------------------------------- remendos
def apply(html, ee, te, ne, out_path):
    import features
    if MARK in html:
        return html
    out_dir = os.path.dirname(os.path.abspath(out_path))
    nx = build_pack(ee, te, ne, out_dir)
    export_ai(nx, ee)
    print(f"wallet_identity: modo {nx['m']}, {len(nx['ix'])} carteiras com etiqueta, {len(nx['fx'])} traders do FOMO fora do Top 50, {len(nx['cv'])} tokens com convergência"
          + (' — DEMONSTRAÇÃO, NÃO PUBLICAR' if DEMO else ''))

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'wallet_identity: ponto de inserção não encontrado/ambíguo: {old[:80]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    js = js_source()
    js = js.replace('function nxIdCv(t) { return t && t.full && NXID.cv[t.full.toLowerCase()] || null; }',
                    'function nxIdCv(t) { const c = t && t.full && NXID.cv[t.full.toLowerCase()]; return c && c.u > Date.now() / 1e3 ? c : null; }')
    boot = ''
    if nx['m'] == 'demo':
        boot = ('addEventListener("DOMContentLoaded",()=>{const b=document.createElement("div");b.id="nxiddemo";b.setAttribute("data-noi18n","");'
                'b.textContent="DEMO · FICTIONAL IDENTITIES";document.body.appendChild(b)});')
    once('function P(e,t,n=!0,a){', MARK + 'const NXID=' + json.dumps(nx, separators=(',', ':'), ensure_ascii=False) + ';\n' + js + '\n' + boot + 'function P(e,t,n=!0,a){')
    # SVG: recorte redondo das fotos dentro das bolhas
    once('<g id="edges"></g>', '<clipPath id="nxidclip" clipPathUnits="objectBoundingBox"><circle cx=".5" cy=".5" r=".5"/></clipPath><g id="edges"></g>')
    # ranking (página inicial): rosto + @ + pontos das etiquetas; filtros e busca em cima da tabela
    once('<td>${e.a}</td><td class="n">${e.s.toFixed(1)}</td><td class="n">+${e.c.toFixed(2)}</td>',
         '<td>${e.a}${nxIdMini(e.full)}</td><td class="n">${e.s.toFixed(1)}</td><td class="n">+${e.c.toFixed(2)}</td>')
    once('it("SMART WALLET RANK",ot(', 'it("SMART WALLET RANK",nxIdFB()+ot(')
    # painel lateral da carteira e do token
    once('return`<h3>WALLET PROFILE</h3>${st("NEXORA SCORE"', 'return`<h3>WALLET PROFILE</h3>${nxIdSide(e)}${st("NEXORA SCORE"')
    once('${st("LAST SIGNIFICANT CONNECTION",t.last,0,1)}', '${st("LAST SIGNIFICANT CONNECTION",t.last,0,1)}${nxIdTokSide(t)}')
    # vista da carteira: perfil completo em cima; vista do token: convergência em cima, rostos na tabela de carteiras
    once('return it("TOKENS HOLDINGS",ot(', 'return nxIdProf(t)+it("TOKENS HOLDINGS",ot(')
    once('return it("CONNECTED WALLET RANK",ot(', 'return nxIdConvSec(t)+it("CONNECTED WALLET RANK",ot(')
    once('<td>${a.a}</td><td class="n">${e.tw.toFixed(1)}%</td>', '<td>${a.a}${nxIdMini(a.full)}</td><td class="n">${e.tw.toFixed(1)}%</td>')
    # Bubble Map: anéis, foto e selo (variantes com e sem o visual novo das bolhas)
    once('je[t.id]={id:t.id,k:"w",d:t,g:a,r:n,', 'nxIdG(a,t,n),je[t.id]={id:t.id,k:"w",d:t,g:a,r:n,')
    # traders do FOMO sorteados no meio das bolhas: criados na 1ª vista; o cartão aberto fecha a cada troca de vista
    once('function V(e=!0,t){R(),', 'function V(e=!0,t){nxIdFxV(),R(),')
    # sugestão "FOMO bubbles" entre as perguntas prontas do terminal (só quando existe algum perfil do FOMO)
    if nx['fx'] or any(e['l'] & BITS['FOMO'] for e in nx['ix'].values()):
        html = features.once_any(html, [('"Bubble map",', '"Bubble map","FOMO bubbles",'), ('"Best wallet?","Top token?","How is the score built?",', '"Best wallet?","FOMO bubbles","Top token?","How is the score built?",')], 'wallet_identity')
        # tradução da sugestão só com a chave ligada (o pacote de português do site público não muda)
        import sys
        sys.path.insert(0, os.path.join(HERE, 'i18n'))
        __import__('pt').UI.setdefault('FOMO bubbles', 'Bolhas do FOMO')
    # Mandy: perguntas de identidade ANTES da trava de conselho financeiro ("buying" contém "buy")
    html = features.once_any(html, [
        ('if(!/[$]|0x/.test(t)&&De(t,"how to buy"', '{const nxq=nxIdAsk(t,a,s,i,o);if(nxq)return nxq}if(!/[$]|0x/.test(t)&&De(t,"how to buy"'),
        ('if(De(t,"buy","sell","invest","comprar"', '{const nxq=nxIdAsk(t,a,s,i,o);if(nxq)return nxq}if(De(t,"buy","sell","invest","comprar"')], 'wallet_identity')
    once('Et(n),nxRender(e,n),', 'Et(n),nxRender(e,n),nxIdTurn(e,n),')
    once('o=a.length>30?a.slice(0,29)+"…":a,r=e.match(ke);', 'o=a.length>30?a.slice(0,29)+"…":a,r=nxIdWho(e)?null:e.match(ke);')
    once('ct("// WALLET PROFILE","RANK #"+(t.indexOf(s)+1))+lt(s.a,1)+', 'ct("// WALLET PROFILE","RANK #"+(t.indexOf(s)+1))+nxIdMtSide(s)+lt(s.a,1)+')
    once('rt(ae[e.w].a,e.tw.toFixed(1)+"%"', 'rt(nxIdHandle(ae[e.w].full)||ae[e.w].a,e.tw.toFixed(1)+"%"')
    if features.on('mapa_terminal'):
        once('c.drawImage(spr, n.x - r, n.y - r, 2 * r, 2 * r);', 'c.drawImage(spr, n.x - r, n.y - r, 2 * r, 2 * r);\nw && nxIdTM(c, n, w, r, lite);')
        once('html = `<b>${nxTMesc(w.a)}</b>', 'html = `<b>${nxTMesc(w.a)}</b>${nxIdTip(w.full)}')
        # centro com foto: sem o "#16" por cima do rosto; o @ no lugar do endereço curto (centro e anéis)
        once('nxTMtxt(c, s, n.x, n.y + fs * .36, "center", "#fff", n.a);', 'n.nxph || nxTMtxt(c, s, n.x, n.y + fs * .36, "center", "#fff", n.a);')
        once('w.a + " · " + w.s.toFixed(1), n.x, n.y + n.r + 22', '(nxIdHandle(w.full) || w.a) + " · " + w.s.toFixed(1), n.x, n.y + n.r + 22')
        once('nxTMtxt(c, n.lab, ox, oy, al,', 'nxTMtxt(c, nxIdLab(n), ox, oy, al,')
        # vista "f" (bolhas do FOMO): FOMO no centro, os traders do FOMO do mapa em volta (sem ranking) e os tokens que seguram
        once('const at = (a, R) => [g.cx + Math.cos(a) * R * ax, g.cy + Math.sin(a) * R];\nif (v.k === "o") {',
             'const at = (a, R) => [g.cx + Math.cos(a) * R * ax, g.cy + Math.sin(a) * R];\nif (v.k === "f") return nxIdTMf(S, at);\nif (v.k === "o") {')
        once('k !== "w" && k !== "t") { k = "o"; id = ""; }', 'k !== "w" && k !== "t" && k !== "f") { k = "o"; id = ""; }')
        once('v.k === "o" ? B("wallets") : P(v.k, v.id)', 'v.k === "o" || v.k === "f" ? B("wallets") : P(v.k, v.id)')
        once('if (b.dataset.k) { const v = {k: b.dataset.k, id: b.dataset.id || ""};', 'if (b.dataset.k === "x") return nxIdTMx(b.dataset.id);\nif (b.dataset.k) { const v = {k: b.dataset.k, id: b.dataset.id || ""};')
        once('let html;\nif (n.k === "w") {', 'let html;\nif (n.k === "x" || n.k === "f") html = nxIdTMtip(n);\nelse if (n.k === "w") {')
        once('if (n.ring === 0) { nxTMsnd("metal");', 'if (n.k === "x") return nxIdTMx(n.id);\nif (n.ring === 0) { nxTMsnd("metal");')
        once('const S = nxTMS; if (!S || v.k === "o") return;', 'const S = nxTMS; if (!S || v.k === "o" || v.k === "f") return;')
        once('else if (n.k === "wallets") v = {k: "o", id: ""};', 'else if (n.k === "wallets") v = {k: "o", id: ""};\nif (nxIdFxWant()) v = {k: "f", id: ""};')
        once('} else if (/\\b(maps?|mapa|', '} else if (v && v.k === "f" || /\\b(maps?|mapa|')
        once('x.k === "w" ? D.W[x.id].a : D.T[x.id].sym, on =', 'x.k === "w" ? D.W[x.id].a : x.k === "f" ? "FOMO" : D.T[x.id].sym, on =')
        once('S.leg.textContent = v.k === "o" ?', 'S.leg.textContent = v.k === "f" ? nxIdT("fxleg") : v.k === "o" ?')
        once(': v.k === "w" ? D.W[v.id].a : D.T[v.id].sym;', ': v.k === "w" ? D.W[v.id].a : v.k === "f" ? "FOMO" : D.T[v.id].sym;')
        once('(n.k === "w" ? D.W[n.id].a : D.T[n.id].sym)', '(n.k === "w" ? D.W[n.id].a : n.k === "x" ? n.lab : D.T[n.id].sym)')
        once('const w = n.k === "w" ? D.W[n.id] : null, tk = n.k === "t" ? D.T[n.id] : null, hov = n.key === hk;',
             'const w = n.k === "w" ? D.W[n.id] : n.k === "x" ? nxIdTMw(n.id) : null, tk = n.k === "t" ? D.T[n.id] : null, hov = n.key === hk;')
        once('const tk = n.k === "t" ? D.T[n.id] : null, w = n.k === "w" ? D.W[n.id] : null, s = tk ? tk.sym : "#" + D.rk[w.id];',
             'if (n.k === "f") { nxIdTMhub(c, S, n); continue; }\nconst tk = n.k === "t" ? D.T[n.id] : null, w = n.k === "w" ? D.W[n.id] : null, s = tk ? tk.sym : "#" + D.rk[w.id];')
    if features.on('bolhas_novas'):
        # com foto dentro da bolha, o nome vai por fora (não cobre o rosto)
        once('1.84*r>=w&&1.5*r>=h&&K.unshift(', '1.84*r>=w&&1.5*r>=h&&!n.g.classList.contains("nxid-p")&&K.unshift(')
        once('a.textContent=n.k==="w"?d.a:d.sym', 'a.textContent=n.k==="w"?nxIdHandle(d.full)||d.a:d.sym')
        once('const nxl=e.n.k==="t"?e.n.d.sym:e.n.d.a', 'const nxl=e.n.k==="t"?e.n.d.sym:nxIdHandle(e.n.d.full)||e.n.d.a')
        # os nomes das bolhas do FOMO entram na mesma arrumação dos nomes (ninguém cobre ninguém)
        once('C.push([p[0]*P,p[1]*P,n.r*n.ts*P,n])});C.forEach(', 'C.push([p[0]*P,p[1]*P,n.r*n.ts*P,n])});v==="wallets"&&nxIdFxC(C,P);C.forEach(')
    if features.on('cabalas'):
        once('<span>${nxcbA(w[0])}</span></h4>', '<span>${nxcbA(w[0])}</span></h4>${nxIdStrip("0x"+w[0])}')
    return html
