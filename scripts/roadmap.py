"""ROADMAP: terminal de visita guiada com a Mandy (pedido do dono em 13/12/2026, prompt "NEXORA Roadmap Terminal Mandy").

O item ROADMAP do menu (antes "SOON") abre um terminal de tela cheia no estilo da chegada da NEXORA CABALS: fundo azul-preto,
azuis da NEXORA e o dourado da Cabals só na seleção, na fala ativa e no destaque. A Mandy (retrato e poses oficiais) dá as
boas-vindas e oferece COMEÇAR VISITA, ESCOLHER UMA PERGUNTA e PULAR ABERTURA. À esquerda, os 8 capítulos (o Cabals com o
selo EM TESTE). Cada capítulo leva para a tela de verdade: a parte explicada fica acesa (contorno dourado; o resto escurece,
mas a página continua clicável) e a Mandy fala num painel no canto (folha embaixo no celular). Perguntas prontas por
capítulo: a pergunta aparece como mensagem do visitante, ela responde (voz gravada, palavras acendendo no tempo da voz) e
oferece ME MOSTRA ou a ação exata (ABRIR FICHA, ABRIR O TERMINAL…). Tocar em algo da página ou abrir uma tela que fala
(terminal, FOMO, NEXORA FM, a Mandy da Cabals) recolhe o Roadmap no botão "◂ VOLTAR AO ROADMAP", que volta à mesma etapa.
- Catálogo fechado em scripts/roadmap_lines.py (falas por id; nada chama o modelo). A pergunta do cálculo da nota responde a
  fala fixa de sigilo. Vozes: chave 'rm' de data/voice_lines.json (python3 scripts/mandy_tts.py en|pt).
- Etapa e pergunta guardadas na sessão (nx_rt); voz liga/desliga no painel (nx_rtv) e respeita o VOZ da Mandy do site.
- Link direto: #roadmap. Esc: painel → capítulos → sai (o foco volta ao item ROADMAP).
- Cores próprias --rtg (dourado) e --rtb (azul): --g, --a, --b e --bg são da NEXORA FM (tipo cor).
- Código legível em scripts/roadmap.js. Aplicado pelo build_site.py depois do token_bar (chave 'roadmap_mandy';
  desligada, volta o item ROADMAP com o selo SOON).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import features  # noqa: E402
import roadmap_lines as LN  # noqa: E402
from mandy_tts import vk  # noqa: E402

MARK = '/*nx-roadmap*/'

CSS = MARK + r'''.mi.rm .nw{margin-left:12px;font:400 9.5px/1 var(--f2);letter-spacing:.18em;color:#f3dca8;border:1px solid rgba(240,200,120,.5);padding:4px 6px 3px;border-radius:9px;background:rgba(240,200,120,.08)}
#nxrt{--rtg:240,200,120;--rtb:110,140,255;position:fixed;inset:0;z-index:9100;pointer-events:none;color:#e8edff;font:300 13px/1.5 var(--f2);letter-spacing:.01em}
#nxrt[hidden]{display:none}#nxrt button{cursor:pointer;color:inherit}
#nxrt button:focus-visible{outline:1px solid #f6e3b8;outline-offset:2px}
#nxrt .rt-hl{outline:1.5px solid rgba(var(--rtg),.95)!important;outline-offset:3px;box-shadow:0 0 24px rgba(var(--rtg),.4)!important;animation:rtHl 1.5s ease-in-out infinite}
@keyframes rtHl{50%{outline-offset:6px}}
.rt-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.rt-hud{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;gap:12px;background:radial-gradient(700px 400px at 50% 55%,rgba(60,84,220,.22),transparent 70%),#03060d;opacity:0;visibility:hidden;transition:opacity .3s,visibility 0s .3s}
#nxrt.hud .rt-hud{visibility:visible;transition:opacity .3s}#nxrt.hud.hin .rt-hud{opacity:1}
.rt-hud small,.rt-hud em{font:400 10px/1 var(--f2);letter-spacing:.4em;color:#8d97bd;font-style:normal}.rt-hud em{color:#f3dca8}
.rt-hud b{font:600 34px/1 var(--f1);letter-spacing:.3em;color:#fff;text-shadow:0 0 24px rgba(var(--rtb),.6)}
.rt-hud i{position:relative;width:220px;height:2px;overflow:hidden;background:rgba(var(--rtb),.2)}
.rt-hud i::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent,#f2cf86,transparent);animation:rtLoad .8s linear infinite}
@keyframes rtLoad{from{transform:translateX(-100%)}to{transform:translateX(100%)}}
.rt-spot{position:absolute;left:0;top:0;width:0;height:0;border-radius:12px;pointer-events:none;opacity:0;box-shadow:0 0 0 1.5px rgba(var(--rtg),.95),0 0 26px 2px rgba(var(--rtg),.32),0 0 0 200vmax rgba(3,6,16,.6);transition:opacity .35s,left .45s cubic-bezier(.3,.8,.2,1),top .45s cubic-bezier(.3,.8,.2,1),width .45s cubic-bezier(.3,.8,.2,1),height .45s cubic-bezier(.3,.8,.2,1)}
.rt-spot.ring{box-shadow:0 0 0 1.5px rgba(var(--rtg),.95),0 0 26px 2px rgba(var(--rtg),.36)}
.rt-spot.on{opacity:1}#nxrt.con .rt-spot,#nxrt.hud .rt-spot{display:none}
.rt-spot::after{content:"";position:absolute;inset:-6px;border-radius:16px;border:1px solid rgba(var(--rtg),.55);animation:rtPulse 1.9s ease-out infinite}
@keyframes rtPulse{0%{opacity:.9;transform:scale(.99)}100%{opacity:0;transform:scale(1.035)}}
.rt-con{position:absolute;inset:0;pointer-events:auto;display:grid;grid-template-columns:300px 1fr;grid-template-rows:auto 1fr;background:radial-gradient(1100px 700px at 62% 108%,rgba(60,84,220,.34),transparent 62%),radial-gradient(700px 480px at 0 0,rgba(var(--rtb),.1),transparent 60%),linear-gradient(180deg,#050915,#03060d);opacity:0;visibility:hidden;transition:opacity .4s,visibility 0s .4s}
.rt-con::before{content:"";position:absolute;inset:0;pointer-events:none;opacity:.5;background:linear-gradient(rgba(var(--rtb),.05) 1px,transparent 1px) 0 0/100% 46px,linear-gradient(90deg,rgba(var(--rtb),.04) 1px,transparent 1px) 0 0/46px 100%;-webkit-mask:radial-gradient(900px 600px at 60% 60%,#000,transparent 75%);mask:radial-gradient(900px 600px at 60% 60%,#000,transparent 75%)}
#nxrt.con.in .rt-con{opacity:1;visibility:visible;transition:opacity .4s}
.rt-top{position:relative;grid-column:1/-1;display:flex;align-items:center;gap:10px;padding:16px 24px;border-bottom:1px solid rgba(var(--rtb),.18)}
.rt-top>span{flex:1}
.rt-brand b{display:block;font:600 22px/1 var(--f1);letter-spacing:.26em;color:#fff;text-shadow:0 0 20px rgba(var(--rtb),.5)}
.rt-brand small{display:block;margin-top:6px;font:400 9.5px/1 var(--f2);letter-spacing:.3em;color:#8d97bd}
.rt-exit,.rt-navt,.rt-bk{height:34px;padding:0 14px;border:1px solid rgba(var(--rtb),.4);border-radius:6px;background:rgba(10,16,40,.6);font:500 13px/1 var(--f1);letter-spacing:.2em;white-space:nowrap;transition:border-color .2s,box-shadow .2s}
.rt-exit:hover,.rt-navt:hover,.rt-bk:hover{border-color:#cdd8ff;box-shadow:0 0 14px rgba(var(--rtb),.4)}
.rt-navt{display:none}
.rt-vo{flex:none;width:34px;height:34px;padding:0;border:1px solid rgba(var(--rtb),.4);border-radius:50%;background:rgba(10,16,40,.6);display:grid;place-items:center;transition:border-color .2s,box-shadow .2s}
.rt-vo:hover{border-color:#dfe6ff;box-shadow:0 0 12px rgba(var(--rtb),.5)}
.rt-vo svg{width:16px;height:16px;fill:none;stroke:#dfe6ff;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.rt-vo .x,.rt-vo.off .w{display:none}.rt-vo.off .x{display:inline}.rt-vo.off{opacity:.7}
.rt-nav{position:relative;padding:22px 16px 22px 24px;border-right:1px solid rgba(var(--rtb),.14);overflow:auto}
.rt-cap{display:block;margin:0 0 12px 6px;font:400 9.5px/1 var(--f2);letter-spacing:.3em;color:#8d97bd}
.rt-nav ol{list-style:none;margin:0;padding:0;display:grid;gap:6px}
.rt-nav button{width:100%;display:flex;align-items:center;gap:12px;padding:10px 12px;border:1px solid rgba(var(--rtb),.16);border-radius:10px;background:rgba(10,16,40,.45);text-align:left;transition:border-color .2s,background .2s}
.rt-nav button:hover,.rt-nav button:focus-visible{border-color:rgba(var(--rtg),.7);background:rgba(var(--rtg),.06)}
.rt-nav button[aria-current]{border-color:rgba(var(--rtg),.8);box-shadow:inset 3px 0 0 #f2cf86}
.rt-nav .no{min-width:24px;font:600 18px/1 var(--f1);letter-spacing:.06em;color:#f3dca8}
.rt-nav .lb{flex:1;min-width:0}.rt-nav .lb b{display:block;font:500 14px/1.1 var(--f1);letter-spacing:.18em;color:#fff}
.rt-nav .lb small{display:block;margin-top:4px;font:300 11px/1.35 var(--f2);color:#9aa3c7}
.rt-nav em,.rt-n em,.rt-bl h4 em{padding:3px 5px 2px;border:1px solid rgba(var(--rtg),.5);border-radius:8px;font:400 8.5px/1 var(--f2);font-style:normal;letter-spacing:.16em;white-space:nowrap;color:#f3dca8;background:rgba(var(--rtg),.06)}
.rt-nav i{font-style:normal;font-size:12px;color:#8fe0b4}
.rt-stage{position:relative;overflow:hidden}
.rt-fig{--h:min(74vh,680px);position:absolute;bottom:0;height:var(--h);width:calc(var(--h)*1.4334);left:calc(30% - var(--h)*.7167);transform:translateY(16%);opacity:0;transition:transform .7s cubic-bezier(.2,.8,.2,1) .1s,opacity .45s .1s}
#nxrt.con.in .rt-fig{transform:none;opacity:1}
.rt-floor{position:absolute;left:22%;right:22%;bottom:-14%;height:66%;border-radius:50%;background:radial-gradient(closest-side,rgba(79,109,255,.46),rgba(79,109,255,.13) 55%,transparent)}
.rt-fig picture{position:absolute;inset:0;opacity:0;transition:opacity .28s;transform-origin:50% 100%;animation:rtBreath 4.6s ease-in-out infinite}
.rt-fig picture.on{opacity:1}
.rt-fig img{display:block;width:100%;height:100%;object-fit:contain;object-position:50% 100%;filter:drop-shadow(-5px -2px 10px rgba(120,150,255,.3)) drop-shadow(6px -2px 12px rgba(240,200,120,.14))}
@keyframes rtBreath{0%,100%{transform:none}50%{transform:translateY(-.5%) scale(1.004)}}
.rt-bub{position:absolute;left:calc(30% + min(74vh,680px)*.28);right:4%;top:50%;max-width:540px;padding:22px 24px 18px;border:1px solid rgba(var(--rtb),.34);border-radius:14px;background:linear-gradient(180deg,rgba(16,24,60,.96),rgba(7,10,24,.97));box-shadow:inset 0 1px 0 rgba(170,190,255,.3),0 30px 80px -24px #000;opacity:0;transform:translate(16px,-50%);transition:opacity .4s .2s,transform .5s .2s cubic-bezier(.2,.8,.2,1)}
#nxrt.con.in .rt-bub{opacity:1;transform:translate(0,-50%)}
.rt-bub::before{content:"";position:absolute;left:-8px;top:38%;width:14px;height:14px;transform:rotate(45deg);background:#0f1736;border-left:1px solid rgba(var(--rtb),.34);border-bottom:1px solid rgba(var(--rtb),.34)}
.rt-bub[hidden],.rt-bank[hidden]{display:none}
.rt-hd{display:flex;align-items:baseline;gap:12px}
.rt-hd .who{font:600 28px/1 var(--f1);letter-spacing:.18em;color:#f6e3b8;text-shadow:0 0 18px rgba(var(--rtg),.35)}
.rt-hd .role{font:400 9.5px/1 var(--f2);letter-spacing:.26em;color:#9aa3c7}
.rt-eq{display:inline-flex;gap:3px;align-items:flex-end;height:12px;margin-left:auto;opacity:.22;transition:opacity .3s}
.rt-eq i{width:3px;height:100%;border-radius:1px;background:linear-gradient(#f2cf86,#6f8cff);transform-origin:50% 100%;transform:scaleY(.25)}
#nxrt.talk .rt-eq{opacity:1}#nxrt.talk .rt-eq i{animation:rtEq .8s ease-in-out infinite}
.rt-eq i:nth-child(2){animation-delay:-.2s!important}.rt-eq i:nth-child(3){animation-delay:-.5s!important}.rt-eq i:nth-child(4){animation-delay:-.35s!important}.rt-eq i:nth-child(5){animation-delay:-.65s!important}
@keyframes rtEq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}
.rt-tx{margin:14px 0 0;font:400 15px/1.65 var(--f2);color:#eef1ff}
.rt-tx span{opacity:.28;transition:opacity .18s}.rt-tx span.v,.rt-tx.all span{opacity:1}
.rt-act{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.rt-act button{min-height:40px;padding:0 16px;border:1px solid rgba(var(--rtb),.45);border-radius:6px;background:rgba(10,16,40,.6);font:500 13.5px/1 var(--f1);letter-spacing:.18em;transition:border-color .2s,box-shadow .2s,background .2s}
.rt-act button:hover{border-color:#cdd8ff;box-shadow:0 0 14px rgba(var(--rtb),.45)}
.rt-act .go,.rt-dock .rt-act button,.rt-next{border-color:rgba(var(--rtg),.82)!important;background:linear-gradient(180deg,rgba(var(--rtg),.22),rgba(var(--rtg),.07))!important;color:#fff0cf!important}
.rt-act .go:hover,.rt-dock .rt-act button:hover,.rt-next:hover{box-shadow:0 0 18px rgba(var(--rtg),.4)}
.rt-act .sk{min-height:40px;padding:0 4px;border:0;background:none;font:400 11px/1 var(--f2);letter-spacing:.12em;color:#9aa3c7!important;text-decoration:underline;text-underline-offset:3px}
.rt-act .sk:hover{box-shadow:none;color:#fff!important}
.rt-act button.busy{opacity:.75;cursor:progress}
.pulse{animation:rtGlow 1.6s ease-in-out 3}
@keyframes rtGlow{0%,100%{box-shadow:0 0 0 0 rgba(var(--rtg),0)}50%{box-shadow:0 0 0 5px rgba(var(--rtg),.14),0 0 22px rgba(var(--rtg),.38)}}
.rt-bank{position:absolute;left:calc(30% + min(74vh,680px)*.26);right:4%;top:24px;bottom:24px;max-width:640px;display:flex;flex-direction:column;border:1px solid rgba(var(--rtb),.3);border-radius:14px;background:linear-gradient(180deg,rgba(16,24,60,.95),rgba(7,10,24,.97));box-shadow:inset 0 1px 0 rgba(170,190,255,.3),0 30px 80px -24px #000}
.rt-bank header{display:flex;align-items:center;gap:14px;padding:14px 18px;border-bottom:1px solid rgba(var(--rtb),.2)}
.rt-bank header b{font:600 18px/1 var(--f1);letter-spacing:.22em;color:#f6e3b8}
.rt-bk{height:32px;padding:0 12px;font-size:12px;letter-spacing:.16em}
.rt-bl{overflow:auto;padding:4px 18px 18px;overscroll-behavior:contain}
.rt-bl section{margin-top:14px}
.rt-bl h4{margin:0 0 8px;font:500 10px/1.3 var(--f2);letter-spacing:.22em;color:#9aa3c7;text-transform:uppercase}
.rt-bl button{display:block;width:100%;margin:0 0 6px;padding:10px 12px;border:1px solid rgba(var(--rtb),.18);border-radius:8px;background:rgba(10,16,40,.5);text-align:left;font:400 13.5px/1.4 var(--f2);color:#e8edff;transition:border-color .2s,background .2s}
.rt-bl button:hover,.rt-bl button:focus-visible{border-color:rgba(var(--rtg),.7);background:rgba(var(--rtg),.06)}
.rt-dock{position:absolute;left:0;top:0;width:min(400px,calc(100vw - 32px));max-height:calc(100vh - 96px);display:flex;flex-direction:column;pointer-events:auto;border:1px solid rgba(var(--rtb),.38);border-radius:14px;background:linear-gradient(180deg,rgba(14,21,54,.97),rgba(6,9,22,.98));box-shadow:inset 0 1px 0 rgba(170,190,255,.3),0 26px 70px -20px #000,0 0 0 1px rgba(0,0,0,.4);visibility:hidden;opacity:0;transform:translateY(10px);transition:opacity .3s,transform .35s,visibility 0s .3s,left .45s cubic-bezier(.3,.8,.2,1),top .45s cubic-bezier(.3,.8,.2,1)}
#nxrt.dock.in .rt-dock{visibility:visible;opacity:1;transform:none;transition:opacity .3s,transform .35s,visibility 0s,left .45s cubic-bezier(.3,.8,.2,1),top .45s cubic-bezier(.3,.8,.2,1)}
.rt-dh{display:flex;align-items:center;gap:10px;padding:12px 12px 10px 14px;border-bottom:1px solid rgba(var(--rtb),.16)}
.rt-av{position:relative;flex:none;width:48px;height:48px}
.rt-avi{position:absolute;inset:0;display:block;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 38%,#22307a,#080c1e 72%);border:1.5px solid rgba(var(--rtg),.75);box-shadow:0 0 14px rgba(var(--rtb),.35)}
.rt-avi picture{display:block}.rt-avi img{position:absolute;width:421.5%;max-width:none;height:auto;left:-160.75%;top:17.7%}
.rt-av .ring{position:absolute;inset:-5px;border-radius:50%;border:1.5px solid rgba(var(--rtg),.6);opacity:0}
#nxrt.talk .rt-dock .rt-av .ring{animation:rtRing 1.1s ease-out infinite}
@keyframes rtRing{0%{opacity:.85;transform:scale(.92)}100%{opacity:0;transform:scale(1.18)}}
.rt-dt{flex:1;min-width:0}
.rt-n{display:block;font:400 9px/1.4 var(--f2);letter-spacing:.24em;color:#9aa3c7}
.rt-h{display:block;margin-top:4px;font:600 16px/1.15 var(--f1);letter-spacing:.12em;color:#f6e3b8}
.rt-dock .rt-vo,.rt-ib{width:30px;height:30px}
.rt-ib{flex:none;padding:0;border:1px solid rgba(var(--rtb),.35);border-radius:50%;background:rgba(10,16,40,.6);font:400 13px/1 var(--f2);transition:border-color .2s,box-shadow .2s}
.rt-ib:hover{border-color:#dfe6ff;box-shadow:0 0 12px rgba(var(--rtb),.45)}
.rt-cv{flex:none;padding:10px 14px 0}
.rt-you{width:fit-content;max-width:88%;margin:0 0 8px auto;padding:7px 10px;border:1px solid rgba(var(--rtb),.3);border-radius:10px 10px 2px 10px;background:rgba(var(--rtb),.1);font:400 12.5px/1.45 var(--f2);color:#dfe6ff}
.rt-you[hidden]{display:none}
.rt-you small{display:block;margin-bottom:3px;font:400 8.5px/1 var(--f2);letter-spacing:.24em;color:#9aa3c7}
.rt-say{position:relative;padding:9px 12px 10px;border-left:2px solid rgba(var(--rtg),.5);border-radius:2px 10px 10px 2px;background:rgba(var(--rtg),.04);transition:border-color .3s}
#nxrt.talk .rt-say{border-left-color:#f2cf86}
.rt-dock .rt-tx{margin:0;padding-right:22px;font-size:13.5px;line-height:1.6}
.rt-say .rt-eq{position:absolute;right:9px;bottom:9px}
.rt-note{margin:8px 14px 0;padding:7px 10px;border:1px dashed rgba(var(--rtg),.45);border-radius:8px;font:400 11.5px/1.4 var(--f2);color:#f3dca8}
.rt-note[hidden]{display:none}
.rt-dock .rt-act{margin:10px 14px 0;gap:8px}.rt-dock .rt-act:empty{display:none}
.rt-dock .rt-act button{min-height:36px;padding:0 14px;font-size:12.5px;letter-spacing:.16em}
.rt-qs{display:flex;flex-direction:column;min-height:0;margin:10px 14px 0;padding-top:6px;border-top:1px solid rgba(var(--rtb),.14)}
.rt-qt{align-self:flex-start;height:26px;padding:0;border:0;background:none;font:400 9.5px/1 var(--f2);letter-spacing:.24em;color:#9aa3c7}
.rt-qt:hover{color:#fff}
.rt-ql{display:none;flex-wrap:wrap;gap:6px;margin-top:4px;overflow:auto;overscroll-behavior:contain}
.rt-dock.qo .rt-ql{display:flex}
.rt-ql button{padding:7px 11px;border:1px solid rgba(var(--rtb),.3);border-radius:14px;background:rgba(10,16,40,.55);text-align:left;font:400 12px/1.3 var(--f2);color:#e2e8ff;transition:border-color .2s,background .2s}
.rt-ql button:hover,.rt-ql button:focus-visible{border-color:rgba(var(--rtg),.75);background:rgba(var(--rtg),.07)}
.rt-ql button[aria-current]{border-color:rgba(var(--rtg),.9);background:rgba(var(--rtg),.13);color:#fff0cf}
.rt-df{flex:none;display:flex;align-items:center;gap:6px;margin-top:10px;padding:10px 14px 12px;border-top:1px solid rgba(var(--rtb),.14)}
.rt-df span{flex:1}
.rt-df button{height:32px;padding:0 10px;border:1px solid rgba(var(--rtb),.38);border-radius:6px;background:rgba(10,16,40,.6);font:500 12px/1 var(--f1);letter-spacing:.14em;white-space:nowrap;transition:border-color .2s,box-shadow .2s}
.rt-df button:hover{border-color:#cdd8ff}.rt-df button:disabled{opacity:.3;cursor:default}
.rt-dock.sheet{left:8px!important;right:8px;top:auto!important;bottom:calc(8px + env(safe-area-inset-bottom));width:auto;max-height:58vh}
.rt-dock.sheet.up{top:calc(8px + env(safe-area-inset-top))!important;bottom:auto}
.rt-pill{position:absolute;right:16px;bottom:calc(16px + env(safe-area-inset-bottom));display:flex;align-items:center;gap:10px;height:46px;padding:0 18px 0 6px;pointer-events:auto;border:1px solid rgba(var(--rtg),.8);border-radius:23px;background:linear-gradient(180deg,rgba(20,28,66,.97),rgba(8,11,26,.98));box-shadow:0 14px 40px -10px #000,0 0 18px rgba(var(--rtg),.25);font:500 13px/1 var(--f1);letter-spacing:.18em;color:#fff0cf;visibility:hidden;opacity:0;transform:translateY(8px);transition:opacity .3s,transform .3s,visibility 0s .3s,box-shadow .2s}
#nxrt.pill.in .rt-pill{visibility:visible;opacity:1;transform:none;transition:opacity .3s,transform .3s,visibility 0s,box-shadow .2s}
.rt-pill:hover{box-shadow:0 14px 40px -10px #000,0 0 24px rgba(var(--rtg),.5)}
.rt-pill .rt-av{width:34px;height:34px}.rt-pill b{font-weight:500}
@media (max-width:900px){.rt-con{grid-template-columns:240px 1fr}.rt-nav{padding:18px 12px 18px 16px}.rt-nav .lb small{display:none}}
@media (max-width:760px){.rt-con{grid-template-columns:1fr}.rt-top{padding:calc(10px + env(safe-area-inset-top)) 12px 10px;gap:8px}.rt-brand b{font-size:17px;letter-spacing:.2em}.rt-brand small{font-size:8.5px;letter-spacing:.22em}
.rt-navt{display:inline-flex;align-items:center;height:34px;padding:0 10px;font-size:12px;letter-spacing:.12em}.rt-exit{padding:0 10px;font-size:12px;letter-spacing:.12em}
.rt-nav{position:absolute;z-index:3;left:8px;right:8px;top:calc(62px + env(safe-area-inset-top));max-height:calc(100% - 80px);display:none;padding:12px;border:1px solid rgba(var(--rtb),.3);border-radius:12px;background:#070c1c;box-shadow:0 24px 60px -10px #000}
.rt-con.nav .rt-nav{display:block}.rt-nav .lb small{display:block}
.rt-fig{--h:min(46vh,560px);left:calc(50% - var(--h)*.7167)}
.rt-bub{left:10px;right:10px;top:10px;max-width:none;padding:16px 16px 14px;transform:translateY(-10px)}#nxrt.con.in .rt-bub{transform:none}
.rt-bub::before{left:calc(50% - 7px);top:auto;bottom:-8px;border-left:0;border-right:1px solid rgba(var(--rtb),.34);background:#08102a}
.rt-hd .who{font-size:23px}.rt-tx{font-size:13.5px;line-height:1.6}.rt-act{gap:8px;margin-top:12px}.rt-act button{flex:1 1 auto;min-height:38px;padding:0 10px;font-size:12.5px;letter-spacing:.12em}.rt-act .sk{flex:0 1 auto}
.rt-con.bk .rt-fig{display:none}.rt-bank{left:8px;right:8px;top:8px;bottom:8px;max-width:none}
.rt-pill{right:auto;left:50%;transform:translate(-50%,8px);bottom:calc(10px + env(safe-area-inset-bottom))}#nxrt.pill.in .rt-pill{transform:translateX(-50%)}}
@media (orientation:portrait) and (max-width:760px) and (max-height:700px){.rt-fig{--h:36vh}}
@media (orientation:landscape) and (max-height:500px){.rt-top{padding:8px 16px}.rt-brand small{display:none}.rt-fig{--h:86vh}.rt-bub{top:50%;padding:14px 16px 12px}.rt-hd .who{font-size:20px}.rt-tx{margin-top:8px;font-size:12.5px;line-height:1.5}.rt-act{margin-top:10px}.rt-act button{min-height:34px}
.rt-dock{max-height:calc(100vh - 24px)}.rt-dock:not(.sheet){width:min(360px,calc(100vw - 32px))}.rt-av{width:38px;height:38px}.rt-h{font-size:14px}.rt-dock .rt-tx{font-size:12.5px;line-height:1.5}}
@media (max-width:640px){.rt-dh{padding:10px 10px 8px 12px}.rt-av{width:40px;height:40px}.rt-h{font-size:14.5px}.rt-cv{padding:8px 12px 0}.rt-dock .rt-tx{font-size:13px;line-height:1.55}.rt-dock .rt-act,.rt-qs{margin-left:12px;margin-right:12px}.rt-df{padding:8px 12px 10px;margin-top:8px}.rt-df button{padding:0 8px;letter-spacing:.08em}.rt-ql{max-height:26vh}}
@media (max-width:380px){.rt-df button{font-size:11px;padding:0 6px;letter-spacing:.04em}}
@media (prefers-reduced-motion:reduce){#nxrt,#nxrt *,#nxrt *::before,#nxrt *::after{transition:none!important;animation:none!important}}
'''

ITEM_OLD = '  ROADMAP<span class="soon">SOON</span></button></li>'
TB_LISTENER = ('r&&r.addEventListener("click",()=>{const s=r.querySelector(".soon");s.classList.remove("fl");s.offsetWidth;'
               's.classList.add("fl");say("Roadmap coming soon")})')


def _bust(html):
    imgs = {}
    for m in re.finditer(r'assets/mt/b(\d\d)\.[0-9a-f]+\.(webp|avif)', html):
        imgs.setdefault(m.group(2), {})[int(m.group(1))] = m.group(0)
    if not imgs.get('webp') or len(imgs['webp']) != 18:
        raise SystemExit('roadmap: imagens do busto da Mandy (assets/mt/bNN) não encontradas no site')
    B = {k: [v.get(j, '') for j in range(18)] for k, v in imgs.items()}
    B.setdefault('avif', [''] * 18)
    return B


def _main_networks():
    """O capítulo DADOS diz que o mapa principal mostra a Elysium: confere nos dados do build."""
    try:
        w = json.load(open(os.path.join(ROOT, 'data', 'nexora_wallets.json')))
        rows = w.get('wallets', w) if isinstance(w, dict) else w
        nets = {str(r.get('chain', '')).lower() for r in rows if isinstance(r, dict) and r.get('chain')}
        return nets
    except Exception:
        return set()


def build_data(html):
    man = json.load(open(os.path.join(ROOT, 'data', 'voice_lines.json')))
    chs = LN.build(features.on)
    miss, L = [], {}
    for lang in LN.LANGS:
        g = man.get(lang, {})
        files = dict(g.get('files', {})); files.update(g.get('rm', {}))

        def item(t):
            f = files.get(vk(t))
            if not (f and os.path.exists(os.path.join(ROOT, f))):
                miss.append((lang, t[:40])); f = ''
            return [t, f]
        q = {}
        for c in chs:
            for x in c['qs']:
                q[c['id'] + '.' + x['id']] = [x[lang][0], item(x[lang][1])]
        L[lang] = {'ui': LN.UI[lang], 'intro': item(LN.INTRO[lang]), 'outro': item(LN.OUTRO[lang]),
                   'ch': [[c[lang][0], c[lang][1], item(c[lang][2])] for c in chs], 'q': q}
    if miss:
        print(f'roadmap: {len(miss)} falas sem gravação (rode scripts/mandy_tts.py en|pt): {miss[:2]}')
    S = [{'id': c['id'], 'pose': c['pose'], 'cues': c['cues'], 'state': c['state'],
          'qs': [{k: x[k] for k in ('id', 'acts', 'secret', 'el') if k in x} for x in c['qs']]} for c in chs]
    return {'S': S, 'L': L, 'B': _bust(html)}


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'roadmap: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    nets = _main_networks()
    if nets and nets != {'elysium'}:
        print(f'roadmap: AVISO o mapa principal tem as redes {sorted(nets)}; revise a resposta "Como escolho outra rede?" '
              'em scripts/roadmap_lines.py')
    src = open(os.path.join(ROOT, 'scripts', 'roadmap.js'), encoding='utf-8').read()
    src = src.split('*/', 1)[1] if src.startswith('/*') else src   # o cabeçalho fica só no arquivo-fonte
    data = json.dumps(build_data(html), ensure_ascii=False, separators=(',', ':'))
    once('</style>', CSS + '</style>')
    # item ROADMAP do menu: sai o selo SOON (e o aviso "Roadmap coming soon"), entra o NEW; sem a faixa do token, o item é criado
    i = html.find(ITEM_OLD)
    current = re.search(r'<li><button class="mi rm" type="button" data-nav aria-haspopup="dialog" aria-controls="nxroadmap"><span class="bul"></span>(\d\d)  ROADMAP</button></li>', html)
    if current:
        once(current.group(0), _item(current.group(1)))
    elif i >= 0:
        j = html.rfind('<li><button class="mi rm"', 0, i)
        n = re.search(r'(\d\d)  ROADMAP', html[j:i + len(ITEM_OLD)]).group(1)
        html = html[:j] + _item(n) + html[i + len(ITEM_OLD):]
        if TB_LISTENER in html:
            once(TB_LISTENER, 'void 0')
    else:
        import token_bar
        k = html.find(token_bar.LOCK)
        end = html.find(token_bar.MENU_END) if k < 0 else k
        if end < 0:
            raise SystemExit('roadmap: menu não encontrado')
        nav = html[html.rfind('<nav', 0, end):end]
        html = html[:end] + _item('%02d' % (nav.count('<li>') + 1)) + html[end + (len(token_bar.LOCK) if k >= 0 else 0):]
    once('function P(e,t,n=!0,a){', MARK + 'const NXRTD=' + data + ';' + src +
         'document.getElementById("nxrtb")?.addEventListener("click",e=>{e.preventDefault();nxrtOpen()});function P(e,t,n=!0,a){')
    # com o console aberto ou o foco no painel, o terminal da Mandy não captura as teclas
    if 'function nxOvl(){' in html:
        once('function nxOvl(){', 'function nxOvl(){if(self.nxrtOvl&&nxrtOvl())return!0;')
    # com o console de tela cheia aberto, as animações do site param (como com a NEXORA CABALS e a FM)
    once('!a.matches&&!Ht.open', '!a.matches&&!Ht.open&&!self.nxRtCon')
    once('!document.hidden&&!Tt&&!Ht.open', '!document.hidden&&!Tt&&!Ht.open&&!self.nxRtCon')
    once('||document.hidden||Ht.open', '||document.hidden||Ht.open||self.nxRtCon')
    return html


def _item(n):
    return (f'<li><button class="mi rm" id="nxrtb" type="button" data-nav aria-haspopup="dialog" title="NEXORA ROADMAP">'
            f'<span class="bul"></span>{n}  ROADMAP<span class="nw">NEW</span></button></li>')
