"""NU METAL STUDIO (pedido do dono, 03/12/2026): página studio.html para compor o NU METAL do rádio à mão.

Grade de 16 passos × 10 faixas (guitarra, solo, harmonia, bumbo, caixa, chimbal, condução, prato, scratch), lista de
compassos, notas (com oitava, duração, acento/2ª voz), BPM, swing, distorção, volume e mudo por faixa, desfazer (Ctrl+Z),
predefinições, exportar/importar código. "USAR NO RÁDIO" grava a música em localStorage (nx_nm_song) e a estação NU METAL
do site passa a tocar ela (ao vivo, se o site estiver aberto em outra aba).

Fica fora do site (pedido do dono: "quero aqui nesse chat, não no site final"): é publicado como página privada no chat.
O dono copia o código (NXNM1:...) e cola no chat; o Claude grava em data/numetal_song.json.
Instrumentos: os que já existem no NU METAL do site + UOOOM (faixa nova, para o dono ouvir; se ele não quiser, sai).
O som é o mesmo do site: o motor do rádio (radio.py, de nxF até NXD) + o tocador de numetal.py, com a mesma cadeia de áudio
(compressor, lowpass 5200, eco e reverb) montada aqui.
"""
import json
import os
import re

import numetal
import radio


def _engine():
    js = radio.JS
    a = js.index('function nxF')
    b = js.index('NXR.st=[')
    return js[a:b]


def _fonts(html):
    return '\n'.join(re.findall(r"@font-face\{[^}]*\}", html)[:5])


CSS = r'''
:root{color-scheme:dark;--bg:#030409;--ink:#e6ebf7;--dim:#8d97ad;--cob:#2445ff;--cob2:#4f6dff;--cob3:#8fa3ff;--acid:#b4ff3a;--red:#ff4d6d;--line:rgba(143,163,255,.16);--f1:'Barlow Condensed','Arial Narrow',sans-serif;--f2:'IBM Plex Mono',ui-monospace,monospace}
*{box-sizing:border-box;min-width:0}html,body{margin:0;background:radial-gradient(1200px 600px at 70% -10%,rgba(36,69,255,.22),transparent 60%),var(--bg);color:var(--ink);font-family:var(--f2);font-size:13px;min-height:100%}
button,input,select{font:inherit;color:inherit}
button{background:rgba(79,109,255,.10);border:1px solid var(--line);border-radius:6px;padding:6px 10px;cursor:pointer;letter-spacing:.06em;transition:background .15s,border-color .15s}
button:hover{background:rgba(79,109,255,.22);border-color:rgba(143,163,255,.4)}button.on{background:var(--cob);border-color:var(--cob2);color:#fff}
button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--acid);outline-offset:1px}
select,input[type=number]{background:#0a0e1c;border:1px solid var(--line);border-radius:6px;padding:5px 6px}
input[type=range]{accent-color:var(--cob2);width:110px;vertical-align:middle}
header{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:14px 18px;border-bottom:1px solid var(--line);background:rgba(3,4,9,.7);backdrop-filter:blur(8px);position:sticky;top:0;z-index:5}
header h1{font-family:var(--f1);font-weight:500;font-size:26px;letter-spacing:.14em;margin:0}header h1 i{color:var(--red);font-style:normal}
header a{color:var(--cob3);text-decoration:none;font-size:12px;letter-spacing:.1em}header a:hover{color:#fff}
.sp{flex:1}.st{font-size:11px;color:var(--dim);letter-spacing:.08em}.st b{color:var(--acid);font-weight:400}
main{padding:14px 18px 60px;max-width:1280px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1fr);gap:14px}
.pn{border:1px solid var(--line);border-radius:10px;background:linear-gradient(180deg,rgba(20,28,60,.55),rgba(8,11,24,.55));box-shadow:0 1px 0 rgba(255,255,255,.04) inset,0 10px 30px -12px rgba(0,0,30,.8);padding:12px 14px}
.pn h2{font-family:var(--f1);font-weight:500;font-size:13px;letter-spacing:.2em;color:var(--cob3);margin:0 0 10px}
.row{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center}.row label{display:flex;align-items:center;gap:6px;font-size:11px;color:var(--dim);letter-spacing:.08em}
.row label output{color:var(--ink);min-width:30px}
#play{font-family:var(--f1);font-size:18px;letter-spacing:.16em;padding:8px 22px;background:var(--cob);color:#fff;border-color:var(--cob2)}#play.go{background:var(--red);border-color:#ff8aa0}
.bars{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.bars .b{min-width:38px;font-family:var(--f1);font-size:15px;padding:5px 8px;position:relative}
.bars .b.pl::after{content:"";position:absolute;left:6px;right:6px;bottom:2px;height:2px;background:var(--acid);border-radius:2px}
.cols{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:14px}@media (max-width:900px){.cols{grid-template-columns:minmax(0,1fr)}}
.pal{display:flex;flex-wrap:wrap;gap:5px}.pal button{min-width:44px;padding:6px 4px;font-size:12px}.pal button.sc{border-color:rgba(180,255,58,.35)}.pal button.on{background:var(--acid);color:#061000;border-color:var(--acid)}
.grid-wrap{overflow-x:auto;padding-bottom:4px}
.grid{display:grid;grid-template-columns:196px repeat(16,minmax(34px,1fr));gap:3px;width:max(100%,800px)}
.th{display:flex;align-items:center;gap:5px;font-family:var(--f1);font-size:14px;letter-spacing:.1em;padding-right:4px}
.th .nm{flex:1;text-align:left;background:none;border:0;padding:4px 2px;color:var(--c)}.th .nm:hover{color:#fff}
.th .m{padding:2px 6px;font-size:11px}.th .m.on{background:var(--red);border-color:var(--red)}
.th input[type=range]{width:44px}
.hd{font-size:10px;color:var(--dim);text-align:center;padding:2px 0}.hd.q{color:var(--cob3)}.hd.now{color:var(--acid)}
.c{height:34px;border-radius:5px;background:rgba(143,163,255,.06);border:1px solid rgba(143,163,255,.08);cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:10px;user-select:none;-webkit-user-select:none;position:relative}
.c.q4{background:rgba(143,163,255,.11)}.c:hover{border-color:rgba(143,163,255,.4)}
.c.n{background:color-mix(in srgb,var(--c) 70%,transparent);border-color:var(--c);color:#061000;font-weight:400;justify-content:flex-start;padding-left:6px;overflow:hidden;white-space:nowrap}
.c.n.x::after{content:"!";position:absolute;right:5px;top:2px;font-size:10px}
.c.d1{background:color-mix(in srgb,var(--c) 45%,transparent);border-color:var(--c)}.c.d2{background:var(--c);border-color:#fff}
.c.tl{background:repeating-linear-gradient(45deg,color-mix(in srgb,var(--c) 32%,transparent) 0 6px,transparent 6px 12px);border-color:color-mix(in srgb,var(--c) 50%,transparent)}
.c.now{box-shadow:0 0 0 2px var(--acid) inset}
.uom{display:flex;gap:16px;flex-wrap:wrap;align-items:center}
#uomgo{font-family:var(--f1);font-size:26px;letter-spacing:.12em;padding:12px 26px;background:linear-gradient(135deg,#1d2a10,#3a5a10);border-color:var(--acid);color:var(--acid)}
#uomgo:active{transform:scale(.97)}
.gv{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}.gv button{text-align:left;padding:10px 12px;display:grid;gap:4px}.gv b{font-family:var(--f1);font-weight:500;font-size:18px;letter-spacing:.12em;color:var(--red)}.gv button.on b{color:#fff}.gv small{color:var(--dim);font-size:11px;letter-spacing:.02em;line-height:1.4}.gv button.on small{color:#dfe5ff}
.hint{color:var(--dim);font-size:11px;line-height:1.6;margin:8px 0 0}
.hint kbd{border:1px solid var(--line);border-radius:4px;padding:0 4px;font-family:inherit}
textarea{width:100%;height:70px;background:#0a0e1c;color:var(--ink);border:1px solid var(--line);border-radius:6px;font:11px var(--f2);padding:6px;margin-top:8px}
#toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%) translateY(30px);opacity:0;background:var(--cob);color:#fff;padding:10px 16px;border-radius:8px;transition:.25s;pointer-events:none;letter-spacing:.06em;z-index:9}#toast.on{opacity:1;transform:translateX(-50%)}
.radio-btn{background:var(--acid);color:#061000;border-color:var(--acid);font-weight:400}.radio-btn:hover{background:#d0ff7a}
'''

BODY = r'''<header><h1>NU METAL <i>STUDIO</i></h1><span class="sp"></span><span class="st" id="rst">NEXORA · RÁDIO</span></header>
<main>
<section class="pn"><div class="row">
<button id="play">▶ PLAY</button>
<span class="bars" role="group"><button class="lp" data-l="1" id="lpbar">LOOP BAR</button><button class="lp" data-l="0" id="lpsong">WHOLE SONG</button></span>
<label><span data-t="BPM">BPM</span><input type="number" id="bpm" min="60" max="200" step="1"></label>
<label><span data-t="SWING">SWING</span><input type="range" id="sw" min="1" max="1.3" step=".01"><output id="swo"></output></label>
<label><span data-t="DIST">DISTORTION</span><input type="range" id="dist" min="4" max="60" step="1"><output id="disto"></output></label>
<label><span data-t="VOL">VOLUME</span><input type="range" id="mvol" min="0" max="1.2" step=".01"></label>
</div></section>
<section class="pn"><h2 data-t="BARS">BARS</h2><div class="bars" id="bars"></div>
<div class="row" style="margin-top:10px"><button id="badd" data-t="ADD">+ NEW BAR</button><button id="bdup" data-t="DUP">⧉ DUPLICATE</button><button id="bclr" data-t="CLR">CLEAR BAR</button><button id="bdel" data-t="DEL">✕ DELETE</button><button id="bl" title="◀">◀</button><button id="br" title="▶">▶</button><button id="undo" data-t="UNDO">↶ UNDO</button></div></section>
<div class="cols">
<section class="pn"><h2 data-t="NOTE">NOTE TO PLACE</h2><div class="pal" id="pal"></div>
<div class="row" style="margin-top:10px"><label><span data-t="OCT">OCTAVE</span><button id="om">−</button><output id="oo"></output><button id="op">+</button></label>
<label><span data-t="LEN">LENGTH</span><span class="pal" id="lens"></span></label>
<label><span data-t="PCH">CHORD (harmony)</span><select id="pch"><option value="0">SONG</option><option value="1">MINOR</option><option value="2">DARK</option><option value="3">POWER</option><option value="4">MAJOR</option><option value="5">SUS2</option></select></label>
<label><input type="checkbox" id="ex"><span data-t="EXTRA">ACCENT (guitar) · 2ND VOICE (lead)</span></label></div>
<p class="hint" data-t="HINT1">Click an empty square to place the note · click a note to erase it · drums: click = normal, again = strong, again = off · right-click erases · <kbd>Space</kbd> play/stop · <kbd>Ctrl+Z</kbd> undo.</p></section>
<section class="pn"><h2>UOOOM <small style="color:var(--dim);letter-spacing:.08em">(NOVA · FAIXA EXTRA)</small></h2><div class="uom"><button id="uomgo">UOOOM!</button>
<div class="row"><span class="bars"><button class="um" data-m="rise" data-t="RISE">↗ RISE</button><button class="um" data-m="dive" data-t="DIVE">↘ DIVE</button><button class="um" data-m="flat" data-t="FLAT">→ FLAT</button></span>
<label><span data-t="WOB">WOBBLE</span><input type="range" id="wob" min="0" max="8" step=".5"><output id="wobo"></output></label>
<label><span data-t="VOWEL">VOWEL U→O</span><input type="range" id="vow" min="0" max="1" step=".05"></label></div></div>
<p class="hint" data-t="HINT2">x</p></section>
</div>

<section class="pn"><h2 data-t="KIT">INSTRUMENTS · 4 VERSIONS</h2><div class="gv" id="kits"></div><p class="hint" data-t="HINT5">x</p></section>
<section class="pn"><h2 data-t="GV">GUITAR · 4 VARIATIONS</h2><div class="gv" id="gv"></div><p class="hint" data-t="HINT4">x</p></section>
<section class="pn"><h2 data-t="GRID">BAR</h2><div class="grid-wrap"><div class="grid" id="grid"></div></div>
<div class="row" style="margin-top:10px"><label><span data-t="PADC">HARMONY CHORD</span><select id="padc"><option value="sombrio">DARK</option><option value="menor">MINOR</option><option value="power">POWER</option></select></label>
<label><span data-t="PATK">HARMONY ATTACK</span><input type="range" id="patk" min="0" max="1.5" step=".05"><output id="patko"></output></label>
<label><input type="checkbox" id="bf"><span data-t="BF">BASS FOLLOWS GUITAR</span></label></div></section>
<section class="pn"><h2 data-t="SONG">SONG</h2><div class="row">
<button class="radio-btn" id="exp" data-t="EXP">★ COPY CODE FOR THE CHAT</button>
<select id="pre"><option value="final">NU METAL (final)</option><option value="default">NU METAL (original)</option><option value="uom">UOOOM demo</option><option value="empty">EMPTY</option></select><button id="load" data-t="LOAD">LOAD</button>
<button id="imp" data-t="IMP">IMPORT CODE</button></div>
<textarea id="code" hidden spellcheck="false"></textarea>
<p class="hint" data-t="HINT3">Everything is saved in this browser as you edit. "Use on the radio" makes the NU METAL station of the site play your song (it updates live in an open tab).</p></section>
</main><div id="toast"></div>'''

APP = r'''
const PRE=__PRESETS__,TK=["gtr","lead","pad","uom","kick","snare","hat","ride","crash","scratch"];
const PT=!0;
const T={BPM:"BPM",SWING:"SWING",DIST:"DISTORÇÃO",VOL:"VOLUME",BARS:"COMPASSOS",ADD:"+ NOVO COMPASSO",DUP:"⧉ DUPLICAR",CLR:"LIMPAR COMPASSO",DEL:"✕ APAGAR",UNDO:"↶ DESFAZER",NOTE:"NOTA PARA COLOCAR",OCT:"OITAVA",LEN:"DURAÇÃO",EXTRA:"ACENTO (guitarra) · 2ª VOZ (solo)",
HINT1:"Clique num quadrado vazio para pôr a nota · clique numa nota para apagar · bateria: clique = normal, de novo = forte, de novo = desliga · botão direito apaga · <kbd>Espaço</kbd> toca/para · <kbd>Ctrl+Z</kbd> desfaz.",
RISE:"↗ SOBE",DIVE:"↘ MERGULHA",FLAT:"→ RETO",WOB:"BALANÇO",VOWEL:"VOGAL U→O",HINT2:"Faixa nova (não existe no som original): nota longa e distorcida que abre como uma boca, \"u… o… m\". Ponha na linha UOOOM com duração longa (1/2 ou 1 compasso). Se não gostar, é só deixar a linha vazia ou no mudo.",
GRID:"COMPASSO",KIT:"INSTRUMENTOS · 4 VERSÕES",HINT5:"Mesma música (notas e ritmo), instrumentos totalmente diferentes em cada versão. Clique para ouvir desde o começo; o nome das faixas na grade muda junto.",GV:"GUITARRA · 8 VARIAÇÕES",HINT4:"Cada botão troca a guitarra da música inteira (e o bumbo, que acompanha cada ataque da guitarra, com prato nas notas longas) e toca do começo. Ctrl+Z desfaz. Na grade: PM = abafada (palm mute), !! = guincho (pinch harmonic), ! = acento.",PATK:"ATAQUE DA HARMONIA",PCH:"ACORDE (harmonia)",PADC:"ACORDE DA HARMONIA",BF:"BAIXO SEGUE A GUITARRA",SONG:"MÚSICA",LOAD:"CARREGAR",EXP:"★ COPIAR CÓDIGO PARA O CHAT",IMP:"IMPORTAR CÓDIGO",
HINT3:"Tudo fica salvo neste navegador enquanto você edita. Quando gostar do som, aperte <b>COPIAR CÓDIGO PARA O CHAT</b> e cole o código na conversa com o Claude: ele grava a sua música na estação NU METAL do site."};
const W=(en,pt)=>PT?pt:en;
const KN={ind:{gtr:"GUIT. SINTÉTICA",lead:"SOLO ÁCIDO",pad:"CORO",kick:"BUMBO IND.",snare:"CAIXA METAL",hat:"CHIMBAL",ride:"SINO METAL",crash:"IMPACTO",scratch:"LASER"},orq:{gtr:"CORDAS",lead:"PIANO",pad:"NAIPE",kick:"TAIKÔ",snare:"CAIXA ORQ.",hat:"CHOCALHO",ride:"TRIÂNGULO",crash:"PRATOS+TÍMP.",scratch:"METAIS"},ele:{gtr:"WOBBLE",lead:"SYNTH",pad:"SUPERSAW",kick:"808",snare:"PALMAS",hat:"CHIMBAL",ride:"CHIMB. ABERTO",crash:"RISER",scratch:"LASER"}};
const TRK={gtr:["GUITAR","GUITARRA","#ff4d6d",38],lead:["LEAD","SOLO","#ffb03a",74],pad:["PAD","HARMONIA","#8fa3ff",62],uom:["UOOOM","UOOOM","#b4ff3a",38],kick:["KICK","BUMBO","#4f6dff"],snare:["SNARE","CAIXA","#7f95ff"],hat:["HI-HAT","CHIMBAL","#9fd6ff"],ride:["RIDE","CONDUÇÃO","#c8d0e0"],crash:["CRASH","PRATO","#ffd8ac"],scratch:["SCRATCH","SCRATCH","#e08bff"]};
const NN=["C","C#","D","Eb","E","F","F#","G","Ab","A","Bb","B"],SC=[0,1,3,5,6,7,8,10],nm=m=>NN[m%12]+(Math.floor(m/12)-1);
const LENS=[[1,"1/16"],[2,"1/8"],[4,"1/4"],[8,"1/2"],[16,W("1 BAR","1 COMP.")],[32,W("2 BARS","2 COMP.")]];
const $=s=>document.querySelector(s),cl=o=>JSON.parse(JSON.stringify(o));
const empty=()=>{const B={};TK.forEach(k=>B[k]=Array(16).fill(["gtr","lead","pad","uom"].includes(k)?null:0));return B};
PRE.empty={v:1,name:"EMPTY",bpm:100,sw:1,dist:26,padChord:"sombrio",bassFollow:!0,uom:{mode:"rise",wob:0,vowel:1},vol:{},mute:{},bars:[empty()]};
function valid(s){return s&&Array.isArray(s.bars)&&s.bars.length&&s.bars.length<=128&&s.bars.every(b=>TK.every(k=>Array.isArray(b[k])&&b[k].length===16))}
function fix(s){s.bpm=Math.max(60,Math.min(200,+s.bpm||100));s.sw=Math.max(1,Math.min(1.3,+s.sw||1));s.dist=Math.max(4,Math.min(60,+s.dist||26));s.uom=s.uom||{mode:"rise",wob:0,vowel:1};s.vol=s.vol||{};s.mute=s.mute||{};return s}
let S=(()=>{try{const d=JSON.parse(localStorage.getItem("nx_nm_draft"));if(valid(d))return fix(d)}catch(e){}return cl(PRE.default)})();
let cur=0,loopBar=!0,deg=0,oct=0,len=1,mvol=.9,hist=[],dirty=0;
try{const v=parseFloat(localStorage.getItem("nx_nm_mvol"));v>=0&&(mvol=v)}catch(e){}
function save(){clearTimeout(dirty);dirty=setTimeout(()=>{try{localStorage.setItem("nx_nm_draft",JSON.stringify(S))}catch(e){}},250)}
function snap(){hist.push(JSON.stringify(S));hist.length>80&&hist.shift()}
function undo(){if(!hist.length)return toast(W("Nothing to undo","Nada para desfazer"));S=JSON.parse(hist.pop());cur=Math.min(cur,S.bars.length-1);all();save()}
function toast(t){const e=$("#toast");e.textContent=t;e.classList.add("on");clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove("on"),1800)}
// ---- áudio: a mesma cadeia do site ----
const we={ctx:null,nb:null,m:null,on:!0},xe={};
function audio(){if(we.ctx)return we.ctx.state==="suspended"&&we.ctx.resume();const c=new(window.AudioContext||window.webkitAudioContext)();we.ctx=c;const cp=c.createDynamicsCompressor();we.m=c.createGain();we.m.gain.value=.85;we.m.connect(cp).connect(c.destination);const n=2*c.sampleRate,a=c.createBuffer(1,n,c.sampleRate),d=a.getChannelData(0);for(let i=0;i<n;i++)d[i]=2*Math.random()-1;we.nb=a;
xe.g=c.createGain();xe.g.gain.value=.55*mvol;xe.g.connect(we.m);const lp=c.createBiquadFilter();lp.type="lowpass";lp.frequency.value=5200;lp.connect(xe.g);xe.bus=c.createGain();xe.bus.connect(lp);xe.dl=c.createDelay(1);xe.dl.delayTime.value=3*15/S.bpm;const fb=c.createGain();fb.gain.value=.38;const dlp=c.createBiquadFilter();dlp.type="lowpass";dlp.frequency.value=2200;xe.dl.connect(dlp).connect(fb).connect(xe.dl);dlp.connect(lp);
const L=3*c.sampleRate|0,ir=c.createBuffer(2,L,c.sampleRate);for(let ch=0;ch<2;ch++){const t=ir.getChannelData(ch);for(let i=0;i<L;i++)t[i]=(2*Math.random()-1)*(1-i/L)**3}xe.rv=c.createConvolver();xe.rv.buffer=ir;const rg=c.createGain();rg.gain.value=.5;xe.rv.connect(rg).connect(lp)}
__ENGINE__
__NM__
const P={run:!1,step:0,t:0,q:[],iv:0};
function songStep(){return loopBar?cur*16+(P.step%16):P.step%(S.bars.length*16)}
function tick(){const c=we.ctx,e=60/S.bpm/4;for(;P.t<c.currentTime+.12;){const s=songStep();try{nmStep(S,s,P.t)}catch(err){console.error(err)}P.q.push([s,P.t]);P.step++;P.t+=e*(P.step%2?S.sw:2-S.sw)}}
function play(on){audio();P.run=on==null?!P.run:on;$("#play").textContent=P.run?"■ STOP":"▶ PLAY";$("#play").classList.toggle("go",P.run);clearInterval(P.iv);if(P.run){P.step=0;P.q=[];P.t=we.ctx.currentTime+.06;xe.dl.delayTime.value=3*15/S.bpm;tick();P.iv=setInterval(tick,25)}else{shown(-1);xe.g.gain.cancelScheduledValues(we.ctx.currentTime);xe.g.gain.setValueAtTime(1e-4,we.ctx.currentTime);xe.g.gain.setTargetAtTime(.55*mvol,we.ctx.currentTime+.15,.02)}}
let lastShown=-2;function shown(s){if(s===lastShown)return;lastShown=s;document.querySelectorAll(".now").forEach(e=>e.classList.remove("now"));document.querySelectorAll(".bars .b.pl").forEach(e=>e.classList.remove("pl"));if(s<0)return;const bar=(s>>4)%S.bars.length,b=s%16;const bb=document.querySelector('.bars .b[data-i="'+bar+'"]');bb&&bb.classList.add("pl");if(bar!==cur)return;document.querySelectorAll('[data-s="'+b+'"]').forEach(e=>e.classList.add("now"))}
(function raf(){if(P.run&&we.ctx){const now=we.ctx.currentTime;let s=-1;while(P.q.length&&P.q[0][1]<=now)s=P.q.shift()[0];s>=0&&shown(s)}requestAnimationFrame(raf)})();
function preview(k,m,l){audio();const t=we.ctx.currentTime+.03,e=60/S.bpm/4,B=empty();B[k][0]=TRK[k][3]?[m,l||len,k==="pad"?+$("#pch").value:$("#ex").checked?1:0]:1;nmStep({...S,mute:{},vol:{...S.vol,[k]:S.vol[k]==null?1:S.vol[k]||1},bars:[B]},0,t)}
// ---- tela ----
function noteNow(k){return TRK[k][3]+oct*12+deg}
function renderPal(){const p=$("#pal");p.innerHTML="";for(let i=0;i<=12;i++){const b=document.createElement("button");b.textContent=NN[(2+i)%12]+(i===12?"'":"");b.className=(SC.includes(i%12)?"sc":"")+(i===deg?" on":"");b.onclick=()=>{deg=i;renderPal();preview("gtr",noteNow("gtr"),2)};p.appendChild(b)}
$("#oo").textContent=(oct>0?"+":"")+oct;const L=$("#lens");L.innerHTML="";LENS.forEach(([v,t])=>{const b=document.createElement("button");b.textContent=t;b.className=v===len?"on":"";b.onclick=()=>{len=v;renderPal()};L.appendChild(b)})}
function renderBars(){const w=$("#bars");w.innerHTML="";S.bars.forEach((_,i)=>{const b=document.createElement("button");b.className="b"+(i===cur?" on":"");b.dataset.i=i;b.textContent=i+1;b.onclick=()=>{cur=i;all()};w.appendChild(b)});lastShown=-2}
function renderGrid(){const g=$("#grid"),B=S.bars[cur];g.innerHTML="";g.appendChild(Object.assign(document.createElement("div"),{className:"hd",textContent:W("BAR ","COMPASSO ")+(cur+1)}));for(let i=0;i<16;i++){const h=document.createElement("div");h.className="hd"+(i%4?"":" q");h.dataset.s=i;h.textContent=i%4?"·":i/4+1;g.appendChild(h)}
TK.forEach(k=>{const [en,pt,col,base]=TRK[k],th=document.createElement("div");th.className="th";th.style.setProperty("--c",col);const v=S.vol[k]==null?1:S.vol[k];th.innerHTML='<button class="nm" title="'+W("Preview","Ouvir")+'">'+((KN[S.kit]||{})[k]||W(en,pt))+'</button><button class="m'+(S.mute[k]?" on":"")+'" title="'+W("Mute","Mudo")+'">M</button><button class="m cx" title="'+W("Clear this track in every bar","Limpar esta faixa em todos os compassos")+'">✕</button><input type="range" min="0" max="1.5" step=".05" value="'+v+'" title="'+W("Volume","Volume")+'">';
th.querySelector(".nm").onclick=()=>preview(k,base?noteNow(k):0,base?Math.max(len,k==="uom"?8:1):0);th.querySelector(".cx").onclick=()=>{snap();S.bars.forEach(B=>B[k]=Array(16).fill(base?null:0));renderGrid();save();toast(W(en+" cleared in every bar (Ctrl+Z undoes)",pt+" apagada em todos os compassos (Ctrl+Z desfaz)"))};th.querySelector(".m:not(.cx)").onclick=()=>{snap();S.mute[k]=!S.mute[k];renderGrid();save()};const r=th.querySelector("input");r.onpointerdown=()=>snap();r.oninput=()=>{S.vol[k]=+r.value;save()};g.appendChild(th);
const A=B[k];if(base){let i=0,tail=0;const PB=cur>0&&S.bars[cur-1][k];PB&&PB.forEach((c,j)=>{c&&j+c[1]>16&&(tail=Math.max(tail,j+c[1]-16))});while(i<16){const c=A[i];const el=document.createElement("div");el.dataset.s=i;el.style.setProperty("--c",col);if(c){let sp=Math.min(c[1]||1,16-i);for(let j=i+1;j<i+sp;j++)if(A[j]){sp=j-i;break}el.className="c n"+(c[2]===1&&k!=="pad"?" x":"");el.style.gridColumn="span "+sp;el.textContent=nm(c[0])+(k==="pad"&&c[2]?" "+["","m","5b","5","M","sus2"][c[2]]:"")+(k==="gtr"&&c[2]===2?" PM":"")+(k==="gtr"&&c[2]===3?" !!":"")+(c[1]>1?" ·"+c[1]:"")+(c[1]>16-i?" →":"");el.title=nm(c[0])+" · "+c[1]+"/16";const at=i;el.onclick=()=>{snap();A[at]=null;renderGrid();save()};el.oncontextmenu=ev=>{ev.preventDefault();el.onclick()};g.appendChild(el);i+=sp}else{el.className="c"+(i%4?"":" q4")+(i<tail?" tl":"");const at=i;el.onclick=()=>{snap();const m=noteNow(k);A[at]=[m,len,k==="pad"?+$("#pch").value:$("#ex").checked?1:0];preview(k,m,Math.min(len,8));renderGrid();save()};el.oncontextmenu=ev=>ev.preventDefault();g.appendChild(el);i++}}}
else for(let i=0;i<16;i++){const el=document.createElement("div");el.dataset.s=i;el.style.setProperty("--c",col);el.className="c"+(i%4?"":" q4")+(A[i]?" d"+A[i]:"");const at=i;el.onclick=()=>{snap();A[at]=((A[at]|0)+1)%3;A[at]&&preview(k);renderGrid();save()};el.oncontextmenu=ev=>{ev.preventDefault();if(A[at]){snap();A[at]=0;renderGrid();save()}};g.appendChild(el)}});lastShown=-2}
function renderCtl(){$("#bpm").value=S.bpm;$("#sw").value=S.sw;$("#swo").textContent=Math.round((S.sw-1)*100)+"%";$("#dist").value=S.dist;$("#disto").textContent=S.dist;$("#mvol").value=mvol;$("#padc").value=S.padChord||"sombrio";$("#bf").checked=S.bassFollow!==!1;$("#patk").value=S.padAtk==null?.25:S.padAtk;$("#patko").textContent=(S.padAtk==null?.25:+S.padAtk).toFixed(2)+" s";document.querySelectorAll("#gv button").forEach(b=>b.classList.toggle("on",b.dataset.k===S.gv));document.querySelectorAll("#kits button").forEach(b=>b.classList.toggle("on",b.dataset.k===(S.kit||"metal")));document.querySelectorAll(".um").forEach(b=>b.classList.toggle("on",b.dataset.m===(S.uom.mode||"rise")));$("#wob").value=S.uom.wob||0;$("#wobo").textContent=(S.uom.wob||0)+" Hz";$("#vow").value=S.uom.vowel==null?1:S.uom.vowel;
$("#lpbar").classList.toggle("on",loopBar);$("#lpsong").classList.toggle("on",!loopBar)}
function all(){renderBars();renderGrid();renderCtl();renderPal()}
// textos
document.title="NU METAL STUDIO · NEXORA";document.documentElement.lang=PT?"pt-BR":"en";if(PT){[["0","DA MÚSICA"],["1","MENOR"],["2","SOMBRIO"],["3","POWER"],["4","MAIOR"],["5","SUS2"]].forEach(([v,t])=>$('#pch option[value="'+v+'"]').textContent=t);document.querySelectorAll("[data-t]").forEach(e=>{const v=T[e.dataset.t];v&&(e.innerHTML=v)});$("#lpbar").textContent="LOOP NO COMPASSO";$("#lpsong").textContent="MÚSICA INTEIRA";[["sombrio","SOMBRIO"],["menor","MENOR"],["power","POWER"]].forEach(([v,t])=>$('#padc option[value="'+v+'"]').textContent=t);$('#pre option[value="empty"]').textContent="VAZIO"}
// controles
$("#play").onclick=()=>play();document.querySelectorAll(".lp").forEach(b=>b.onclick=()=>{loopBar=b.dataset.l==="1";renderCtl()});
const num=(id,f)=>{const e=$(id);e.onpointerdown=()=>snap();e.onchange=e.oninput=()=>{f(+e.value);renderCtl();save()}};
num("#bpm",v=>{if(v>=60&&v<=200){S.bpm=v;xe.dl&&(xe.dl.delayTime.value=3*15/v)}});num("#sw",v=>S.sw=v);num("#dist",v=>S.dist=v);num("#patk",v=>S.padAtk=v);num("#wob",v=>S.uom.wob=v);num("#vow",v=>S.uom.vowel=v);
$("#mvol").oninput=()=>{mvol=+$("#mvol").value;xe.g&&xe.g.gain.setTargetAtTime(.55*mvol,we.ctx.currentTime,.05);try{localStorage.setItem("nx_nm_mvol",mvol)}catch(e){}};
$("#padc").onchange=()=>{snap();S.padChord=$("#padc").value;save()};$("#bf").onchange=()=>{snap();S.bassFollow=$("#bf").checked;save()};

document.querySelectorAll(".um").forEach(b=>b.onclick=()=>{snap();S.uom.mode=b.dataset.m;renderCtl();save();uomNow()});
function uomNow(){audio();nmUom(S,TRK.uom[3]+oct*12+deg,Math.max(1.2,len*60/S.bpm/4),we.ctx.currentTime+.03,S.vol.uom==null?1:S.vol.uom||1)}$("#uomgo").onclick=uomNow;
function applyGV(k){const g=PRE.gv[k];S.bars.forEach((B,i)=>{B.gtr=cl(g.bars[i%16]);B.kick=cl(g.kick[i%16]);B.crash=cl(g.crash[i%16])});S.gv=k}
$("#kits").innerHTML=Object.entries(PRE.kits).map(([k,g],i)=>'<button data-k="'+k+'"><b>'+(i+1)+' · '+g[0]+'</b><small>'+g[1]+'</small></button>').join("");
document.querySelectorAll("#kits button").forEach(b=>b.onclick=()=>{snap();S.kit=b.dataset.k;loopBar=!1;cur=0;all();save();play(!0);toast(PRE.kits[S.kit][0])});
$("#gv").innerHTML=Object.entries(PRE.gv).map(([k,g])=>'<button data-k="'+k+'"><b>'+k+' · '+g.n+'</b><small>'+g.d+'</small></button>').join("");
document.querySelectorAll("#gv button").forEach(b=>b.onclick=()=>{const g=PRE.gv[b.dataset.k];snap();applyGV(b.dataset.k);loopBar=!1;cur=0;all();save();play(!0);toast(W("Guitar ","Guitarra ")+b.dataset.k+" · "+g.n)});
$("#om").onclick=()=>{oct=Math.max(-2,oct-1);renderPal()};$("#op").onclick=()=>{oct=Math.min(2,oct+1);renderPal()};
$("#badd").onclick=()=>{snap();S.bars.splice(cur+1,0,empty());cur++;all();save()};$("#bdup").onclick=()=>{snap();S.bars.splice(cur+1,0,cl(S.bars[cur]));cur++;all();save()};
$("#bclr").onclick=()=>{snap();S.bars[cur]=empty();all();save()};$("#bdel").onclick=()=>{if(S.bars.length<2)return toast(W("A song needs at least one bar","A música precisa de pelo menos um compasso"));snap();S.bars.splice(cur,1);cur=Math.min(cur,S.bars.length-1);all();save()};
const mv=d=>{const j=cur+d;if(j<0||j>=S.bars.length)return;snap();[S.bars[cur],S.bars[j]]=[S.bars[j],S.bars[cur]];cur=j;all();save()};$("#bl").onclick=()=>mv(-1);$("#br").onclick=()=>mv(1);$("#undo").onclick=undo;
$("#load").onclick=()=>{const k=$("#pre").value;snap();S=fix(cl(PRE[k]));cur=0;all();save();toast(W("Loaded (Ctrl+Z undoes)","Carregada (Ctrl+Z desfaz)"))};
const enc=s=>btoa(unescape(encodeURIComponent(JSON.stringify(s)))),dec=t=>JSON.parse(decodeURIComponent(escape(atob(t.trim()))));
$("#exp").onclick=()=>{const a=$("#code");a.hidden=!1;a.value="NXNM1:"+enc(S);a.select();const ok=()=>toast(W("Code copied: paste it in the chat","Código copiado: cole no chat")),no=()=>{try{document.execCommand("copy")&&ok()}catch(e){toast(W("Select the code below and copy it","Selecione o código abaixo e copie"))}};try{navigator.clipboard.writeText(a.value).then(ok,no)}catch(e){no()}};
$("#imp").onclick=()=>{const a=$("#code");if(a.hidden||!a.value.trim()){a.hidden=!1;a.value="";a.placeholder=W("Paste the code here and press IMPORT again","Cole o código aqui e aperte IMPORTAR de novo");return a.focus()}try{const s=dec(a.value.replace(/^NXNM1:/,""));if(!valid(s))throw 0;snap();S=fix(s);cur=0;all();save();toast(W("Imported","Importada"))}catch(e){toast(W("Invalid code","Código inválido"))}};
addEventListener("keydown",e=>{if(e.target.matches("input,textarea,select"))return;if(e.code==="Space"){e.preventDefault();play()}else if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="z"){e.preventDefault();undo()}else if(e.key==="ArrowLeft"&&cur>0){cur--;all()}else if(e.key==="ArrowRight"&&cur<S.bars.length-1){cur++;all()}});
// pedido do dono (03/12/2026): começar sem a guitarra em nenhum compasso (uma vez; Ctrl+Z traz de volta)
// v3: harmonia nova (ataque 0,25 s, acordes variados) + UOOOM encaixado no 4º compasso de cada frase (balanço 0 Hz, vogal 0)
(()=>{let v=0;try{v=+localStorage.getItem("nx_nm_v")||0}catch(e){}if(v>=6)return;snap();S=fix(cl(PRE.final));cur=0;try{localStorage.setItem("nx_nm_v","6")}catch(e){}save()})();
addEventListener("pagehide",()=>{try{localStorage.setItem("nx_nm_draft",JSON.stringify(S))}catch(e){}});
all();
'''


def build(out_dir):
    html = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>NU METAL STUDIO · NEXORA</title><meta name="robots" content="noindex"><link rel="icon" href="data:,">'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;500&family=IBM+Plex+Mono:wght@400&display=swap"><style>' + CSS + '</style></head><body>' + BODY +
            '<script>' + APP.replace('__PRESETS__', numetal.presets_json()).replace('__ENGINE__', _engine()).replace('__NM__', numetal.NM_JS) +
            '</script></body></html>')
    with open(os.path.join(out_dir, 'studio.html'), 'w') as f:
        f.write(html)
    return len(html)


if __name__ == '__main__':
    import sys
    print(build(sys.argv[1] if len(sys.argv) > 1 else '.'))
