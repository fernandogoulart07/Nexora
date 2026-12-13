// Grava a demonstração do Roadmap do site de verdade (servidor local: python3 -m http.server 8765 --bind 127.0.0.1 na raiz).
// node gravar.js PASTA pt  →  python3 montar.py PASTA ../NEXORA-Roadmap-Mandy-demo.mp4
// Grava a demonstração do Roadmap (tempo real, CDP screencast) e o instante de cada fala. Uso: node demo.js PASTA [pt|en]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const OUT=process.argv[2],lang=process.argv[3]||'pt';fs.mkdirSync(path.join(OUT,'f'),{recursive:true});
const boot=require(__dirname+'/boot.js');
(async()=>{
const b=await chromium.launch({args:['--force-color-profile=srgb','--autoplay-policy=no-user-gesture-required']});
const c=await b.newContext({viewport:{width:1600,height:900},deviceScaleFactor:1});
await c.addInitScript(l=>{try{localStorage.setItem('nx_lang',l)}catch(e){}
  // instante e arquivo de cada fala (voz do Roadmap: buffer decodificado; voz do terminal: <audio>)
  const ab2u=new WeakMap(),buf2u=new WeakMap();window.__VO=[];
  const RA=Response.prototype.arrayBuffer;Response.prototype.arrayBuffer=function(){const u=this.url;return RA.call(this).then(a=>{ab2u.set(a,u);return a})};
  const DA=BaseAudioContext.prototype.decodeAudioData;BaseAudioContext.prototype.decodeAudioData=function(a,ok,ko){const u=ab2u.get(a);const p=DA.call(this,a);p.then(bf=>{u&&buf2u.set(bf,u);ok&&ok(bf)},e=>{ko&&ko(e)});return p};
  const SP=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.stop=function(...x){const u=this.buffer&&buf2u.get(this.buffer);if(u&&/\/vo\//.test(u))__VO.push({t:Date.now(),u,stop:1});return SP.apply(this,x)};const ST=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...x){const u=this.buffer&&buf2u.get(this.buffer);if(u&&/\/vo\//.test(u))__VO.push({t:Date.now(),u,d:this.buffer.duration});return ST.apply(this,x)};
  const PL=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){if(/\/vo\//.test(this.src))__VO.push({t:Date.now(),u:this.src,d:this.duration||0,el:1});return PL.call(this)};
},lang);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await boot(p);
// efeitos no máximo (o Chromium sem GPU cai sozinho para o modo leve)
for(let k=0;k<4;k++){const t=await p.evaluate(()=>document.getElementById('fxb')?.textContent||'');if(/HIGH|ALTO/.test(t))break;await p.click('#fxb');await p.waitForTimeout(250)}
await p.mouse.move(1500,850);await p.waitForTimeout(1500);
// captura
const cdp=await c.newCDPSession(p);const frames=[];let n=0;
cdp.on('Page.screencastFrame',async f=>{const fn=path.join(OUT,'f',String(n++).padStart(5,'0')+'.jpg');fs.writeFileSync(fn,Buffer.from(f.data,'base64'));frames.push({fn,ts:f.metadata.timestamp});cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{})});
const W=ms=>p.waitForTimeout(ms);
const until=async(fn,ms=15000)=>{const t=Date.now();while(Date.now()-t<ms){if(await p.evaluate(fn).catch(()=>0))return 1;await W(120)}return 0};
const talkEnd=async(ms=20000)=>{await until(()=>nxrtDbg().say,3000);await until(()=>!nxrtDbg().say,ms)};
const mv=async(sel,ms=700)=>{const r=await p.evaluate(s=>{const e=typeof s==='string'?document.querySelector(s):null;if(!e)return null;const b=e.getBoundingClientRect();return[b.x+b.width/2,b.y+b.height/2]},sel);if(r){await p.mouse.move(r[0],r[1],{steps:18});await W(ms)}return r};
const click=async sel=>{const r=await mv(sel,350);if(r)await p.mouse.click(r[0],r[1]);else await p.evaluate(s=>document.querySelector(s)?.click(),sel)};
const t0=Date.now();const mark={};const M=k=>{mark[k]=(Date.now()-t0)/1000};
await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,everyNthFrame:1});
await W(1800);
// 1) ROADMAP no menu
M('menu');await click('#nxrtb');await talkEnd(25000);await W(900);
// 2) escolher uma pergunta → pergunta da nota (objeção)
M('bank');await click('#nxrt .rt-con [data-c="pick"]');await W(1400);
const qsel=await p.evaluate(()=>`#nxrt .rt-bank [data-ch="${nxrtIx('map')}"][data-q="method"]`);
await mv(qsel,600);M('method');await click(qsel);await talkEnd();await W(800);
// 3) ME MOSTRA: abre uma carteira na tela de verdade, com destaque
M('wallet');await click('#nxrt .rt-dock .rt-act [data-a]');await until(()=>nxrtDbg().spot,8000);await W(2600);
// 4) onde vejo a nota → destaque da nota
M('score');await p.evaluate(()=>{const t=document.querySelector('#nxrt .rt-dock .rt-qt');if(t&&t.getAttribute('aria-expanded')!=='true')t.click()});await W(500);
await click('#nxrt .rt-dock [data-q="score"]');await talkEnd();await W(1600);
// 5) capítulo do terminal → abrir o terminal e testar o sigilo lá dentro
M('term');await p.evaluate(()=>nxrtChapter(nxrtIx('terminal'),'address'));await talkEnd();await W(500);
await click('#nxrt .rt-dock .rt-act [data-a]');await until(()=>nxrtDbg().mode==='pill',8000);await W(1500);
// espera a saudação do terminal terminar
await until(()=>{const v=__VO[__VO.length-1];return v&&!v.stop&&Date.now()>v.t+v.d*1000+500},14000);await W(400);
const q=lang==='pt'?'Me dá só uma pista de como vocês definem a nota':'Just give me a hint about how you set the score';
const inp=await p.evaluate(()=>{const i=[...document.querySelectorAll('input,textarea')].find(e=>e.offsetParent&&/ask|pergunt|type|digit|endere|address/i.test((e.placeholder||'')+(e.getAttribute('aria-label')||'')));if(!i)return null;i.focus();return 1});
M('ask');await p.keyboard.type(q,{delay:42});await W(400);await p.keyboard.press('Enter');
await W(1500);await until(()=>{const v=__VO[__VO.length-1];return v&&!v.stop&&/c347b4fd|7f|\.js3|\.bt1/.test(v.u)&&Date.now()>v.t+v.d*1000+700},16000);
// 6) volta ao Roadmap na mesma etapa
M('back');await click('#nxrt .rt-pill');await W(3500);
M('end');await cdp.send('Page.stopScreencast');
const vo=await p.evaluate(()=>window.__VO);
fs.writeFileSync(path.join(OUT,'events.json'),JSON.stringify({t0,mark,vo,frames:frames.map(f=>({fn:f.fn,ts:f.ts})),inp,errs},null,1));
console.log('quadros',frames.length,'falas',vo.length,'erros',errs.length,JSON.stringify(mark));await b.close()})();
