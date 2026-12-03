"""NU METAL editável (pedido do dono, 03/12/2026): "quero personalizar manualmente, com instrumentos, compassos e tudo".

Uma música do NU METAL é um JSON ("song"):
  {v:1, bpm, sw (swing), dist (distorção), padChord ("sombrio"|"menor"|"power"), bassFollow (baixo segue a guitarra),
   uom: {mode: "rise"|"dive"|"flat", wob (0..8 Hz), vowel (0..1)} (UOOOM: faixa extra, nova), vol: {faixa: 0..1.5}, mute: {faixa: true},
   bars: [ {gtr:[16], lead:[16], pad:[16], kick:[16], snare:[16], hat:[16], ride:[16], crash:[16], scratch:[16]} ]}
  - faixas com nota (gtr, lead, pad): cada passo é null ou [nota MIDI, duração em passos (1..16), extra]
    extra: gtr = 1 acento, 2 abafada (palm mute), 3 guincho (pinch harmonic); lead = segunda voz (terça acima); pad = acorde da nota (0 = o da música, 1 menor, 2 sombrio,
    3 power, 4 maior, 5 sus2).
  padAtk = ataque da harmonia em segundos (padrão 0,25; antes era ~1 s).
  - bateria: 0 (nada), 1 (normal), 2 (forte).
Cada compasso tem 16 passos (semicolcheias).

NM_JS = o tocador (mesmo código no rádio do site e no estúdio). Usa as funções do rádio: nxF, nxTone, nxNoise, NXD,
we.ctx, xe.bus/rv/dl. preset_default() = a NU METAL original do site, escrita nesse formato (ponto de partida do estúdio).
"""
import json
import os

TRACKS = ['gtr', 'lead', 'pad', 'uom', 'kick', 'snare', 'hat', 'ride', 'crash', 'scratch']

NM_JS = r'''const NMCH=["","menor","sombrio","power","maior","sus2"],NM={dz:null,dzb:null,k:0};function nmDist(k,og){og=og||.085;const c=we.ctx;if(!NM.dz||NM.dzb!==xe.bus||NM.k!==k||NM.og!==og){const sh=c.createWaveShaper(),N=2048,cu=new Float32Array(N);for(let i=0;i<N;i++)cu[i]=Math.tanh((i/N*2-1)*k);sh.curve=cu;sh.oversample="4x";const pre=c.createGain(),hp=c.createBiquadFilter(),lp=c.createBiquadFilter(),pk=c.createBiquadFilter(),o=c.createGain();hp.type="highpass";hp.frequency.value=70;lp.type="lowpass";lp.frequency.value=3800;pk.type="peaking";pk.frequency.value=800;pk.gain.value=-6;pk.Q.value=1.1;o.gain.value=og;NM.og=og;pre.connect(hp).connect(sh).connect(lp).connect(pk).connect(o).connect(xe.bus);NM.dz=pre;NM.dzb=xe.bus;NM.k=k}return NM.dz}
function nmUom(S,m,dur,t,v){const c=we.ctx,U=S.uom||{},f0=nxF(m),mode=U.mode||"rise",wob=+U.wob||0,vw=U.vowel==null?1:+U.vowel,end=t+dur;const sh=c.createWaveShaper(),N=1024,cu=new Float32Array(N);for(let i=0;i<N;i++)cu[i]=Math.tanh((i/N*2-1)*(S.dist||26)*.6);sh.curve=cu;const bp=c.createBiquadFilter(),lp=c.createBiquadFilter(),G=c.createGain(),pre=c.createGain();pre.gain.value=.6;bp.type="bandpass";bp.Q.value=2.2+2*vw;lp.type="lowpass";lp.frequency.value=2600;
const a=Math.min(.35*dur,.6);bp.frequency.setValueAtTime(260,t);bp.frequency.exponentialRampToValueAtTime(260+620*vw+120,t+a);bp.frequency.setValueAtTime(260+620*vw+120,Math.max(t+a,end-.45*dur));bp.frequency.exponentialRampToValueAtTime(200,end);
G.gain.setValueAtTime(1e-4,t);G.gain.exponentialRampToValueAtTime(.3*v,t+.05);G.gain.setValueAtTime(.3*v,Math.max(t+.06,end-.12));G.gain.exponentialRampToValueAtTime(1e-4,end+.25);
pre.connect(sh).connect(bp).connect(lp).connect(G).connect(xe.bus);G.connect(xe.rv);
let L=null;if(wob>0){L=c.createOscillator();const LG=c.createGain();L.frequency.value=wob;LG.gain.value=300*vw+150;L.connect(LG).connect(bp.frequency);L.start(t);L.stop(end+.3)}
[[1,"sawtooth"],[1.006,"sawtooth"],[.5,"square"]].forEach(([mul,ty])=>{const x=c.createOscillator();x.type=ty;const f=f0*mul;if(mode==="rise"){x.frequency.setValueAtTime(f/2,t);x.frequency.exponentialRampToValueAtTime(f,t+Math.min(.5*dur,.9))}else if(mode==="dive"){x.frequency.setValueAtTime(f,t);x.frequency.setValueAtTime(f,t+.3*dur);x.frequency.exponentialRampToValueAtTime(f/2,end)}else x.frequency.setValueAtTime(f,t);x.connect(pre);x.start(t);x.stop(end+.3)})}
function nmLead(m,dur,t,g,k,bd){bd=bd||.95;const c=we.ctx,f=nxF(m),end=t+dur;if(!NM.lc||NM.lk!==k){const N=2048;NM.lc=new Float32Array(N);for(let i=0;i<N;i++)NM.lc[i]=Math.tanh((i/N*2-1)*k*1.1);NM.lk=k}if(!NM.ls||NM.lsb!==xe.dl){NM.ls=c.createGain();NM.ls.gain.value=.28;NM.ls.connect(xe.dl);NM.lsb=xe.dl}const sh=c.createWaveShaper();sh.curve=NM.lc;sh.oversample="2x";const hp=c.createBiquadFilter(),pk=c.createBiquadFilter(),lp=c.createBiquadFilter(),G=c.createGain(),pre=c.createGain();pre.gain.value=.7;hp.type="highpass";hp.frequency.value=380;pk.type="peaking";pk.frequency.value=1700;pk.gain.value=4;pk.Q.value=1;lp.type="lowpass";lp.frequency.value=4200;
G.gain.setValueAtTime(1e-4,t);G.gain.exponentialRampToValueAtTime(g,t+.008);G.gain.setValueAtTime(g,Math.max(t+.01,end-.05));G.gain.exponentialRampToValueAtTime(1e-4,end+.08);pre.connect(hp).connect(sh).connect(pk).connect(lp).connect(G);G.connect(xe.bus);G.connect(NM.ls);
const os=[1,1.004].map(mu=>{const x=c.createOscillator();x.type="sawtooth";const ff=f*mu;x.frequency.setValueAtTime(ff*bd,t);x.frequency.exponentialRampToValueAtTime(ff,t+(bd<.9?.09:.04));x.connect(pre);x.start(t);x.stop(end+.12);return x});
if(dur>.35){const L=c.createOscillator(),LG=c.createGain();L.frequency.value=5.6;LG.gain.setValueAtTime(0,t);LG.gain.setValueAtTime(0,t+.22);LG.gain.linearRampToValueAtTime(f*.01,t+.45);L.connect(LG);os.forEach(x=>LG.connect(x.frequency));L.start(t);L.stop(end+.12)}}
function nmWob(m,dur,t,g,e,su){const c=we.ctx,f=nxF(m),end=t+dur,x=c.createOscillator(),y=c.createOscillator(),F=c.createBiquadFilter(),G=c.createGain(),sh=c.createWaveShaper(),N=512,cu=new Float32Array(N);for(let i=0;i<N;i++)cu[i]=Math.tanh((i/N*2-1)*3);sh.curve=cu;x.type="sawtooth";y.type="square";x.frequency.value=f;y.frequency.value=f/2;F.type="lowpass";F.Q.value=9;F.frequency.value=320;const L=c.createOscillator(),LG=c.createGain();L.type="sine";L.frequency.value=1/(e*4);LG.gain.value=su?1100:0;L.connect(LG).connect(F.frequency);if(!su){F.frequency.setValueAtTime(1800,t);F.frequency.exponentialRampToValueAtTime(260,t+Math.min(dur,.18))}G.gain.setValueAtTime(1e-4,t);G.gain.exponentialRampToValueAtTime(g,t+.006);G.gain.setValueAtTime(g,Math.max(t+.01,end-.05));G.gain.exponentialRampToValueAtTime(1e-4,end+.06);x.connect(F);y.connect(F);F.connect(sh).connect(G).connect(xe.bus);[x,y,L].forEach(o=>{o.start(t);o.stop(end+.1)})}
function nmAmp(id,o){const c=we.ctx;NM.am=NM.am||{};let A=NM.am[id];if(A&&A.b===xe.bus)return A.n;const sh=c.createWaveShaper(),N=2048,cu=new Float32Array(N),k=o.k||30;for(let i=0;i<N;i++){const x=i/N*2-1;cu[i]=o.asym?(x>0?Math.tanh(x*k):Math.tanh(x*k*.45)*.8):Math.tanh(x*k)}sh.curve=cu;sh.oversample="4x";const pre=c.createGain(),hp=c.createBiquadFilter(),ls=c.createBiquadFilter(),lp=c.createBiquadFilter(),pk=c.createBiquadFilter(),out=c.createGain();hp.type="highpass";hp.frequency.value=o.hp||80;ls.type="lowshelf";ls.frequency.value=120;ls.gain.value=o.shelf||0;lp.type="lowpass";lp.frequency.value=o.lp||4000;pk.type="peaking";pk.frequency.value=o.mf||800;pk.gain.value=o.mid==null?-6:o.mid;pk.Q.value=o.q||1.1;out.gain.value=o.og||.06;let last=pre.connect(hp).connect(sh).connect(ls).connect(lp).connect(pk).connect(out);if(o.pan&&c.createStereoPanner){const P=c.createStereoPanner();P.pan.value=o.pan;last=last.connect(P)}last.connect(xe.bus);o.rv&&out.connect(xe.rv);NM.am[id]={b:xe.bus,n:pre};return pre}
function nmGtr(m,l,ac,t,e,g,S,v,A,o){const pm=ac===2,dur=pm?Math.min(.12,l*e*.9):Math.max(.09,l*e*.95),su=l>=4&&!pm?1:0,dd=su?dur-.3:dur,lp=pm?(o.pmlp||620):0;g*=(ac===1||ac===3?.3:pm?.27:.25);
const hit=(tt,d,s2,lp2)=>A.forEach((D,i)=>{const dt=i*.007,dn=1+i*.005;nxTone("sawtooth",nxF(m)*dn,tt+dt,d,g,{out:D,a:.002,sus:s2,lp:lp2,lp2:lp2&&o.wah?lp2*3:0});nxTone("sawtooth",nxF(m+7)*dn,tt+dt,d,g*.7,{out:D,a:.002,sus:s2,lp:lp2});nxTone("sawtooth",nxF(m+12)*dn,tt+dt,d,g*.4,{out:D,a:.002,sus:s2,lp:lp2});o.oct&&nxTone("sawtooth",nxF(m-12)*dn,tt+dt,d,g*.5,{out:D,a:.002,sus:s2,lp:lp2||900})});
if(o.gate&&su&&ac!==3){const n=Math.min(l,32);for(let i=0;i<n;i++)hit(t+i*e,e*.62,0,i%4?700:0)}else hit(t,dd,su,lp);
o.tri&&su&&nxTone("sawtooth",nxF(m+6),t,dd,g*.35,{out:A[0],a:.02,sus:su});
o.fb&&su&&l>=8&&nxTone("sine",nxF(m+31),t+.05,dd,.012,{a:dd*.55,sus:1,rv:1});
ac===3&&nxTone("sawtooth",nxF(m+31),t,Math.min(dd,.7),g*.4,{out:A[0],a:.01,to:nxF(m+33),tt:.35});
S.bassFollow!==false&&nxTone(o.bass||"sawtooth",nxF(m-12),t,dd,.08*v,{lp:260,a:.004,sus:su})}
function nmRing(m,dur,t,g){const c=we.ctx,f=nxF(m),end=t+dur,x=c.createOscillator(),y=c.createOscillator(),R=c.createGain(),G=c.createGain(),F=c.createBiquadFilter();x.type="sawtooth";x.frequency.value=f;y.type="sine";y.frequency.value=f*2.31;R.gain.value=0;y.connect(R.gain);F.type="bandpass";F.frequency.value=1800;F.Q.value=.8;G.gain.setValueAtTime(1e-4,t);G.gain.exponentialRampToValueAtTime(g,t+.006);G.gain.setValueAtTime(g,Math.max(t+.01,end-.05));G.gain.exponentialRampToValueAtTime(1e-4,end+.06);x.connect(R).connect(F).connect(G);G.connect(xe.bus);G.connect(xe.dl);[x,y].forEach(z=>{z.start(t);z.stop(end+.1)})}
const NMA={k1:[{k:42,mid:-9,mf:750,hp:85,shelf:4,lp:4600,og:.09,pan:-.75},{k:42,mid:-9,mf:750,hp:85,shelf:4,lp:4600,og:.09,pan:.75}],k2:[{k:30,asym:1,mid:-4,mf:900,hp:70,lp:3600,og:.095,pan:-.4},{k:30,asym:1,mid:-4,mf:900,hp:70,lp:3600,og:.095,pan:.4}],k3:[{k:46,mid:-7,mf:700,hp:90,shelf:3,lp:4200,og:.09,pan:-.6},{k:46,mid:-7,mf:700,hp:90,shelf:3,lp:4200,og:.09,pan:.6}],k4:[{k:34,mid:-5,mf:850,hp:75,shelf:2,lp:3900,og:.09,pan:-.65,rv:1},{k:34,mid:-5,mf:850,hp:75,shelf:2,lp:3900,og:.09,pan:.65,rv:1}]};
const nmA=id=>NMA[id].map((o,i)=>nmAmp(id+i,o));
const KEG=(t,q)=>[[523,.05],[1247,.035],[1873,.025],[2690,.015]].forEach(([f,g])=>nxTone("sine",f,t,.32,g*q,{a:.001,rv:1}));
const NMK={
metal:{gtr(m,l,ac,t,e,g,S,D,v){const pm=ac===2,dur=pm?Math.min(.13,l*e*.9):Math.max(.09,l*e*.95);g*=(ac===1||ac===3?.3:pm?.27:.25);const su=l>=4&&!pm?1:0,dd=su?dur-.35:dur,lp=pm?650:0;ac===3&&nxTone("sawtooth",nxF(m+31),t,Math.min(dd,.7),g*.4,{out:D,a:.01,to:nxF(m+33),tt:.35});nxTone("sawtooth",nxF(m),t,dd,g,{out:D,a:.003,sus:su,lp});nxTone("sawtooth",nxF(m)*1.004,t,dd,g*.8,{out:D,a:.003,sus:su,lp});nxTone("sawtooth",nxF(m+7),t,dd,g*.75,{out:D,a:.003,sus:su,lp});nxTone("sawtooth",nxF(m+12),t,dd,g*.45,{out:D,a:.003,sus:su,lp});S.bassFollow!==false&&nxTone("sawtooth",nxF(m-12),t,dd,.08*v,{lp:280,a:.004,sus:su})},
 lead(m,dur,t,g,S){nmLead(m,dur,t,.012*g,S.dist||26)},
 pad(N,dur,t,g,a){nxChord(N,t,dur,.0098*g,"sawtooth",{a,sus:1,lp:1300,rv:1})},
 kick:(t,q)=>NXD.kick(t,.26*q),snare:(t,q)=>NXD.snare(t,.15*q),hat:(t,q)=>NXD.hat(t,.016*q),ride:(t,q)=>nxNoise(t,.3,.026*q,"highpass",6200,.6,{rv:1}),crash:(t,q)=>nxNoise(t,1.4,.045*q,"highpass",4500,.4,{rv:1}),scratch:(t,q)=>{nxNoise(t,.12,.06*q,"bandpass",900,4);nxNoise(t+.1,.1,.05*q,"bandpass",1700,4)}},
ind:{gtr(m,l,ac,t,e,g,S,D,v){const pm=ac===2,dur=pm?Math.min(.1,l*e*.8):Math.max(.08,l*e*.92),su=l>=4&&!pm?1:0,dd=su?dur-.3:dur;g*=pm?.15:.18;nxTone("square",nxF(m),t,dd,g,{out:D,a:.002,sus:su,lp:pm?500:1600});nxTone("square",nxF(m+12)*1.01,t,dd,g*.6,{out:D,a:.002,sus:su,lp:pm?500:2200});ac===3&&nxTone("square",nxF(m+36),t,.25,g*.25,{out:D,to:nxF(m+24),tt:.25});S.bassFollow!==false&&nxTone("sine",nxF(m-12),t,dd,.12*v,{a:.003,sus:su})},
 lead(m,dur,t,g){nxTone("sawtooth",nxF(m),t,Math.max(.12,dur),.032*g,{lp:3200,lp2:380,q:14,a:.004,dl:1});nxTone("square",nxF(m-12),t,Math.max(.12,dur),.008*g,{lp:900})},
 pad(N,dur,t,g,a){nxChord(N,t,dur,.011*g,"sine",{a,sus:1,rv:1});nxChord(N.map(x=>x+12),t,dur,.0045*g,"triangle",{a:a*1.5,sus:1,lp:2400,rv:1})},
 kick:(t,q)=>{nxTone("triangle",170,t,.28,.34*q,{to:38,tt:.09,a:.001});nxNoise(t,.025,.09*q,"highpass",2500,.7)},snare:(t,q)=>{nxNoise(t,.16,.13*q,"bandpass",3300,2.5,{rv:1});nxTone("square",360,t,.06,.03*q,{to:180,tt:.06,lp:2500})},hat:(t,q)=>nxNoise(t,.025,.03*q,"highpass",9500,.8),ride:(t,q)=>{nxTone("square",1230,t,.09,.008*q,{lp:6000});nxTone("square",1780,t,.07,.006*q,{lp:6000})},crash:(t,q)=>{nxNoise(t,1.2,.05*q,"highpass",3000,.5,{rv:1});nxTone("sawtooth",80,t,.8,.04*q,{to:40,tt:.8,lp:600})},scratch:(t,q)=>nxTone("sawtooth",320,t,.22,.035*q,{to:1500,tt:.2,lp:3500})},
orq:{gtr(m,l,ac,t,e,g,S,D,v){const pm=ac===2,dur=pm?Math.min(.14,l*e*.9):Math.max(.12,l*e*.95),su=l>=4&&!pm?1:0,a=pm?.006:.03;g*=pm?.05:.045;[0,7,12].forEach((x,i)=>{nxTone("sawtooth",nxF(m+x+12),t,dur,g*(i?.7:1),{lp:pm?900:1700,a,sus:su,rv:1});nxTone("sawtooth",nxF(m+x+12)*1.005,t,dur,g*(i?.6:.8),{lp:pm?900:1700,a,sus:su})});S.bassFollow!==false&&nxTone("sawtooth",nxF(m),t,dur,.05*v,{lp:420,a,sus:su});ac===3&&nxTone("sine",nxF(m+36),t,.5,g*1.4,{to:nxF(m+38),tt:.4,rv:1})},
 lead(m,dur,t,g){const d=Math.min(1.6,Math.max(.5,dur*2.2));nxTone("triangle",nxF(m),t,d,.05*g,{a:.002,rv:1});nxTone("sine",nxF(m+12),t,d*.6,.014*g,{a:.002});nxTone("sine",nxF(m+19),t,d*.35,.005*g,{a:.002})},
 pad(N,dur,t,g,a){nxChord(N,t,dur,.0075*g,"sawtooth",{a:Math.max(a,.18),sus:1,lp:1900,rv:1});nxChord(N.map(x=>x+.08),t,dur,.0065*g,"sawtooth",{a:Math.max(a,.22),sus:1,lp:1700})},
 kick:(t,q)=>{nxTone("sine",95,t,.7,.25*q,{to:48,tt:.45,a:.002,rv:1});nxNoise(t,.12,.06*q,"lowpass",320,.7,{rv:1})},snare:(t,q)=>{nxNoise(t,.22,.11*q,"bandpass",2300,.8,{rv:1});nxTone("triangle",210,t,.12,.05*q,{rv:1})},hat:(t,q)=>nxNoise(t,.06,.014*q,"bandpass",6200,2),ride:(t,q)=>{nxTone("sine",2650,t,.9,.006*q,{rv:1});nxTone("sine",3970,t,.6,.003*q)},crash:(t,q)=>{nxNoise(t,2.2,.045*q,"highpass",5200,.3,{rv:1});nxTone("sine",62,t,1.4,.15*q,{to:55,tt:1.4,rv:1})},scratch:(t,q)=>nxChord([50,57,62],t,.28,.022*q,"sawtooth",{lp:1600,a:.015,rv:1})},
k1:{tr:-3,gtr(m,l,ac,t,e,g,S,D,v){nmGtr(m,l,ac,t,e,g,S,v,nmA("k1"),{})},lead(m,dur,t,g,S){nmLead(m,dur,t,.011*g,S.dist||26);nmLead(m+12,dur,t,.004*g,S.dist||26)},pad(N,dur,t,g,a){nxChord(N,t,dur,.009*g,"sawtooth",{a,sus:1,lp:1200,rv:1})},
 kick:(t,q)=>{NXD.kick(t,.24*q);nxNoise(t,.015,.05*q,"highpass",4000,.7)},snare:(t,q)=>{NXD.snare(t,.16*q);nxTone("triangle",240,t,.08,.04*q)},hat:(t,q)=>NXD.hat(t,.016*q),ride:(t,q)=>nxNoise(t,.3,.024*q,"highpass",6500,.6,{rv:1}),crash:(t,q)=>nxNoise(t,1.5,.045*q,"highpass",4300,.4,{rv:1}),scratch:(t,q)=>{nxNoise(t,.1,.06*q,"bandpass",1000,5);nxNoise(t+.09,.12,.05*q,"bandpass",2000,5)}},
k2:{tr:0,gtr(m,l,ac,t,e,g,S,D,v){nmGtr(m,l,ac,t,e,g,S,v,nmA("k2"),{bass:"square"})},lead(m,dur,t,g,S){nmLead(m,dur,t,.012*g,(S.dist||26)*.8)},pad(N,dur,t,g,a){nxChord(N,t,dur,.008*g,"sawtooth",{a,sus:1,lp:1000,rv:1})},
 kick:(t,q)=>{NXD.kick(t,.3*q);q>1.1&&NXD.kick(t+.07,.22*q)},snare:(t,q)=>{NXD.snare(t,.13*q);KEG(t,q)},hat:(t,q)=>NXD.hat(t,.016*q),ride:(t,q)=>KEG(t,q*.55),crash:(t,q)=>{nxNoise(t,1.3,.045*q,"highpass",4000,.4,{rv:1});KEG(t,q)},scratch:(t,q)=>{nxNoise(t,.1,.06*q,"bandpass",900,4);nxNoise(t+.1,.1,.05*q,"bandpass",1700,4)}},
k3:{tr:-3,bar(t,e){nxNoise(t,e*16,.006,"bandpass",420,.5,{rv:1})},gtr(m,l,ac,t,e,g,S,D,v){nmGtr(m,l,ac,t,e,g,S,v,nmA("k3"),{gate:1,tri:1})},lead(m,dur,t,g){nmRing(m,dur,t,.034*g)},pad(N,dur,t,g,a){nxChord(N,t,dur,.008*g,"square",{a,sus:1,lp:900,rv:1})},
 kick:(t,q)=>NXD.kick(t,.25*q),snare:(t,q)=>{NXD.snare(t,.14*q);nxNoise(t,.05,.05*q,"highpass",5000,.6)},hat:(t,q)=>NXD.hat(t,.018*q),ride:(t,q)=>nxNoise(t,.2,.022*q,"bandpass",5200,3,{rv:1}),crash:(t,q)=>{nxNoise(t,1.6,.04*q,"highpass",3800,.4,{rv:1});nxTone("sawtooth",900,t,.5,.015*q,{to:90,tt:.5,lp:2500})},
 scratch:(t,q)=>{[[0,700,1600],[.07,1600,500],[.15,600,2200]].forEach(([d,a,b])=>nxTone("sawtooth",a,t+d,.07,.03*q,{to:b,tt:.07,lp:3500}))}},
k4:{tr:-2,gtr(m,l,ac,t,e,g,S,D,v){nmGtr(m,l,ac,t,e,g,S,v,nmA("k4"),{oct:1,fb:1,wah:1,pmlp:380})},lead(m,dur,t,g,S){nmLead(m,dur,t,.012*g,S.dist||26,.5)},pad(N,dur,t,g,a){nxChord(N,t,dur,.0085*g,"sawtooth",{a,sus:1,lp:1500,rv:1})},
 kick:(t,q)=>NXD.kick(t,.25*q),snare:(t,q)=>NXD.snare(t,.15*q),hat:(t,q)=>NXD.hat(t,.016*q),ride:(t,q)=>NXD.ohat(t,.02*q),crash:(t,q)=>nxNoise(t,1.6,.048*q,"highpass",4200,.4,{rv:1}),scratch:(t,q)=>{nxNoise(t,.12,.06*q,"bandpass",900,4);nxNoise(t+.1,.1,.05*q,"bandpass",1700,4)}}
};
function nmStep(S,s,t){const n=S.bars&&S.bars.length;if(!n)return;const B=S.bars[(s>>4)%n],b=s%16,e=60/(S.bpm||100)/4,V=S.vol||{},M=S.mute||{},on=k=>!M[k]&&(V[k]==null?1:V[k])>0,v=k=>V[k]==null?1:+V[k],K=NMK[S.kit]||NMK.metal,D=S.kit==="ind"?nmDist(55,.058):nmDist(S.dist||26),at=k=>B[k]&&B[k][b];
const tr=K.tr||0;b===0&&K.bar&&K.bar(t,e);let c=at("gtr");c&&on("gtr")&&K.gtr(c[0]+tr,c[1],c[2],t,e,v("gtr"),S,D,v("gtr"));
c=at("lead");if(c&&on("lead")){const[m0,l,h]=c,m=m0+tr,dur=Math.max(.14,l*e*.95),g=v("lead");K.lead(m,dur,t,g,S);h&&K.lead(m+3,dur,t,g*.55,S)}
c=at("pad");if(c&&on("pad")){const[m,l,ch]=c,CH={menor:[0,3,7],sombrio:[0,7,13],power:[0,7,12],maior:[0,4,7],sus2:[0,2,7]},I=CH[NMCH[ch|0]]||CH[S.padChord]||CH.sombrio,dur=Math.max(.3,l*e);K.pad(I.map(x=>m+tr+x),dur,t,v("pad"),Math.max(.005,Math.min(S.padAtk==null?.25:+S.padAtk,dur*.5)))}
c=at("uom");c&&on("uom")&&nmUom(S,c[0],Math.max(.2,c[1]*e),t,v("uom"));
const d=k=>{const x=at(k);return x&&on(k)?(x===2?1.3:1)*v(k):0};let q;["kick","snare","hat","ride","crash","scratch"].forEach(k=>(q=d(k))&&K[k](t,q))}'''


def _empty_bar():
    return {k: [None if k in ('gtr', 'lead', 'pad', 'uom') else 0 for _ in range(16)] for k in TRACKS}


def preset_default():
    """A NU METAL do site (16 compassos) no formato editável."""
    RA = [38, 38, 0, 38, 38, 0, 41, 0, 38, 38, 0, 39, 0, 38, 44, 43]
    RB = [38, 0, 38, 38, 0, 38, 46, 0, 38, 0, 38, 38, 45, 0, 44, 0]
    M = [74, 0, 75, 74, 0, 72, 0, 74, 77, 0, 75, 0, 74, 0, 72, 70, 74, 0, 75, 77, 0, 79, 0, 80, 79, 0, 77, 75, 0, 74, 0, 0]
    bars = []
    for ph in range(16):
        B = _empty_bar()
        if ph == 15:
            for b, m in ((0, 38), (6, 39), (12, 44)):
                B['gtr'][b] = [m, 5, 1]
                B['kick'][b] = 1
                B['crash'][b] = 1
            B['snare'][9] = 1
            B['scratch'][15] = 1
            bars.append(B)
            continue
        R = RA if ph % 8 < 4 else RB
        for b in range(16):
            if R[b]:
                ac = R[b] != 38
                B['gtr'][b] = [R[b], 2 if ac else 1, 1 if ac else 0]
                if b % 2 == 0:
                    B['kick'][b] = 1
            if b % 2 == 1:
                B['hat'][b] = 1
            if b % 4 == 0:
                B['ride'][b] = 1
        B['kick'][0] = 1
        B['snare'][4] = B['snare'][12] = 1
        if ph % 4 == 0:
            B['crash'][0] = 1
        if ph < 8 and ph % 2 == 0:
            B['pad'][0] = [62, 16]
        if ph >= 8:
            for b in range(16):
                m = M[(ph % 2) * 16 + b]
                if m:
                    B['lead'][b] = [m, 2, 1 if ph >= 12 else 0]
        if ph % 2 == 1:
            B['scratch'][15] = 1
        bars.append(B)
    return {'v': 1, 'name': 'NU METAL (original)', 'bpm': 100, 'sw': 1, 'dist': 26, 'padChord': 'sombrio', 'padAtk': 1.0, 'bassFollow': True, 'uom': {'mode': 'rise', 'wob': 0, 'vowel': 1}, 'vol': {}, 'mute': {}, 'bars': bars}


def preset_uom():
    """Demonstração do UOOOM: o riff original com um UOOOM longo a cada 2 compassos."""
    s = preset_default()
    s['name'] = 'UOOOM demo'
    s['bars'] = s['bars'][:4]
    for i, B in enumerate(s['bars']):
        B['lead'] = [None] * 16
        B['pad'] = [None] * 16
        if i % 2 == 0:
            B['uom'][0] = [38, 16]
        B['gtr'] = [None] * 8 + B['gtr'][8:]
    return s


# Harmonia nova (pedido do dono: "ataque menor e mais variações"): progressão em Ré frígio com ritmos diferentes por compasso.
# (passo, nota, duração, acorde)  acorde: 1 menor, 2 sombrio, 3 power, 4 maior, 5 sus2
PAD_NEW = [
    [(0, 62, 16, 2)],
    [(0, 58, 8, 4), (8, 60, 8, 4)],
    [(0, 63, 12, 4), (12, 62, 4, 1)],
    [(0, 62, 4, 5), (4, 62, 4, 5), (8, 65, 8, 4)],
    [(0, 62, 8, 1), (8, 63, 8, 4)],
    [(0, 67, 16, 1)],
    [(0, 58, 6, 4), (6, 60, 6, 4), (12, 63, 4, 4)],
    [(0, 57, 16, 3)],
    [(0, 62, 2, 1), (3, 62, 2, 1), (6, 62, 2, 1), (8, 63, 8, 4)],
    [(0, 65, 8, 4), (8, 63, 8, 4)],
    [(0, 62, 16, 2)],
    [(0, 56, 8, 4), (8, 58, 8, 4)],
    [(0, 62, 4, 1), (4, 63, 4, 4), (8, 65, 4, 4), (12, 67, 4, 1)],
    [(0, 58, 16, 4)],
    [(0, 60, 8, 4), (8, 63, 8, 4)],
    [(0, 62, 16, 2)],
]

# 8 variações finais da guitarra (pedido do dono: "agressiva, inspirada em nu metal; 8 variações e eu escolho uma").
# Notação por passo: letra = nota (D Ré2, e Mib, f Fá, g Sol, a Láb, b Sib, c Dó3, h Ré3; maiúscula = acento), m = Ré abafado
# (palm mute, 1 passo), * = Ré com guincho (pinch harmonic), . = segura a nota anterior, _ = silêncio.
# Uma frase pode ter vários compassos (a nota segura atravessa o compasso).
_N = {'d': 38, 'e': 39, 'f': 41, 'g': 43, 'a': 44, 'b': 46, 'c': 48, 'h': 50}


def _phr(*bars):
    s = ''.join(bars)
    assert len(s) % 16 == 0, (len(s), bars)
    out = [[None] * 16 for _ in range(len(s) // 16)]
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in '._':
            i += 1
            continue
        j = i + 1
        while j < len(s) and s[j] == '.':
            j += 1
        if ch == 'm':
            cell = [38, 1, 2]
        elif ch == '*':
            cell = [38, j - i, 3]
        else:
            cell = [_N[ch.lower()], j - i, 1 if ch.isupper() else 0]
        out[i // 16][i % 16] = cell
        i += 1
    return out


SIL = '_' * 16
STOP = 'D' + '_' * 15
L2 = 'D' + '.' * 31
BRK = 'D.....E.....a...'
C1 = 'D.mm_mD.mm_mE...'
C2 = 'D.......F...E...'
C3 = 'mmmm_mmmA.......'
SY = 'D__D__D_D__D_e..'
SY2 = 'D__D__D_D__D_a..'
SY3 = 'D__D__D_f...e...'
GAL = 'mmDmmDmmDmmDE...'
SQ = '*.......D..._mm_'
RB = 'D.mmF.mmE.mmD.b.'
RC = 'g.....f.....e...'
CH4 = 'mmmm_mmmD.mm_mm_'
GTR_VARS = {
    'A': ('TRATOR', 'palhetada abafada (chug) que explode em notas longas', _phr(*([C1, C2, C1, C3] * 3 + [C1, C2, BRK, STOP]))),
    'B': ('MURALHA', 'paredes de acordes longos, de 1 e 2 compassos', _phr(*(['D' + '.' * 15, 'e.......f.......', L2] * 3 + ['D' + '.' * 15, 'D.......a.......', BRK, STOP]))),
    'C': ('PULO', 'síncope seca para pular junto, cheia de pausas', _phr(*([SY, SY2, SY, SY3] * 3 + [SY, SY2, BRK, STOP]))),
    'D': ('PARA-E-VOLTA', 'golpe e silêncio, depois volta com tudo', _phr(*([STOP, '________mmmmD...', 'E' + '.' * 15, CH4] * 4))),
    'E': ('GRITO', 'guinchos de guitarra (pinch harmonic) entre os riffs', _phr(*([SQ, C2, SQ, C3] * 3 + [SQ, BRK, '*' + '.' * 15, STOP]))),
    'F': ('GALOPE', 'abafadas em galope fechando em notas de meio compasso', _phr(*([GAL, 'D.......E.......', GAL, 'f.......e.......'] * 4))),
    'G': ('ARRASTO', 'doom: notas de 2 compassos e silêncios pesados', _phr(*([L2, SIL, 'e.......f.......', 'a' + '.' * 31, 'g.......f.......', SIL] * 2))),
    'H': ('MISTO', 'a música completa: entra devagar, chug, paredes, riff, pulo e quebra', _phr(SIL, '________mmmmD...', C1, C3, 'D' + '.' * 15, 'e.......f.......', L2, RB, RB, RC, SY, BRK, '*' + '.' * 15, L2)),
}


def _drums(gtr):
    """Bumbo colado na guitarra (cada ataque da guitarra leva bumbo) e prato nas notas longas acentuadas."""
    kick, crash = [], []
    for bar in gtr:
        k, c = [0] * 16, [0] * 16
        hits = [i for i, x in enumerate(bar) if x]
        for i in hits:
            k[i] = 2 if bar[i][2] in (1, 3) else 1
            if bar[i][1] >= 16 and bar[i][2] in (1, 3):
                c[i] = 1
        if not hits:
            k[0] = k[8] = 1
        kick.append(k)
        crash.append(c)
    return kick, crash


def _padcells():
    out = []
    for bar in PAD_NEW:
        row = [None] * 16
        for st, m, ln, ch in bar:
            row[st] = [m, ln, ch]
        out.append(row)
    return out


# Versões de timbre (pedido do dono: "instrumentos semelhantes, guitarra, riff, com variações de timbre e efeitos;
# referência: nu metal de 1999"). Inspiração no gênero (afinação grave, médios cavados, duas guitarras, percussão extra,
# samples e DJ), sem copiar músicas.
# Melodia constante (pedido do dono, 03/12/2026): o solo toca nos 16 compassos, seguindo o ciclo de 4 compassos da guitarra
# escolhida (Ré / Ré-Fá-Mib / Ré / chug-Láb). Compassos 1–4 mais espaçados (entrada), 5–16 completos, terça em 13–15, nota final.
def _mel(st):
    out = [None] * 16
    for i, x in enumerate(st):
        if x:
            out[i] = [x, 2, 0]
    return out


def _mel_long(*notes):
    out = [None] * 16
    for st, m, ln in notes:
        out[st] = [m, ln, 0]
    return out


_ = 0
MA = _mel([74, _, 75, 74, _, 72, _, 74, 77, _, 75, _, 74, _, 72, 70])
MB = _mel([74, _, 75, 77, _, 79, _, 77, 77, _, 79, _, 75, _, 74, 75])
MD = _mel([74, _, 75, 77, _, 79, _, 80, 80, _, 79, _, 77, _, 75, _])
ME = _mel([74, _, 75, 77, _, 79, _, _, 75, _, 77, _, 80, _, 79, _])
MELODY = ([_mel_long((0, 74, 6), (6, 72, 2), (8, 74, 8)), _mel_long((0, 77, 6), (6, 79, 2), (8, 77, 4), (12, 75, 4)),
           _mel_long((0, 74, 6), (6, 72, 2), (8, 70, 8)), _mel_long((0, 80, 8), (8, 79, 4), (12, 77, 4))]
          + [MA, MB, MA, MD] * 2 + [MA, ME, MA, _mel_long((0, 74, 16))])


def final_song():
    """A música escolhida pelo dono (data/numetal_song.json, versão INDUSTRIAL): é a que toca na estação NU METAL do site."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, '..', 'data', 'numetal_song.json')) as f:
        return json.load(f)


def song_json():
    return json.dumps(final_song(), separators=(',', ':'))


KITS = {
    'ind': ('INDUSTRIAL', 'guitarra sintética cortante, solo ácido (303), coro gelado e bateria de metal batido (escolhida pelo dono)'),
    'orq': ('ORQUESTRAL', 'cordas em staccato, contrabaixo, piano, naipe de cordas, tímpanos, taikô e triângulo'),
    'k1': ('RETIFICADOR', 'afinação em Si (bem grave), ganho alto com médios cavados, duas guitarras (esquerda e direita), solo com oitava acima'),
    'k2': ('BARRIL', 'fuzz mais sujo em Ré, percussão de barril de metal na caixa e no prato, bumbo duplo nos golpes fortes'),
    'k3': ('SAMPLER', 'guitarra com gate picotado e trítono dissonante, solo com modulador em anel, ruído de fundo e scratch de DJ'),
    'k4': ('WHAMMY', 'afinação em Dó, oitava abaixo na guitarra, microfonia nas notas longas, wah nas abafadas, solo com alavanca'),
}


def presets_json():
    return json.dumps({'default': preset_default(), 'uom': preset_uom(), 'final': final_song(), 'kits': KITS, 'pad': _padcells(), 'gv': {k: dict(zip(('n', 'd', 'bars', 'kick', 'crash'), (n, d, b) + _drums(b))) for k, (n, d, b) in GTR_VARS.items()}}, separators=(',', ':'))
