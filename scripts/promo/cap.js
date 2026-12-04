// Capturas do site para os vídeos (1600x900, escala 2)
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1600,height:900},deviceScaleFactor:2});
await ctx.addInitScript(()=>{try{localStorage.setItem('nx_lang','en')}catch(e){}});
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8123/index.html?fx=high');await p.waitForTimeout(1500);await p.mouse.click(700,430);
await p.waitForTimeout(7000);try{await p.click('#skip',{timeout:800})}catch(e){}await p.waitForTimeout(2500);
await p.addStyleTag({content:'#cur{display:none!important}'});
const on=await p.evaluate(()=>document.querySelector('#mtog').getAttribute('aria-pressed'));if(on!=='true')await p.evaluate(()=>document.querySelector('#mtog').click());
await p.waitForTimeout(3000);
await p.click('button[data-menu="tokens"]');await p.waitForTimeout(3000);await p.mouse.move(1599,450);await p.waitForTimeout(800);
const R=s=>p.evaluate(s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height].map(v=>Math.round(v*10)/10)},s);
const info={};info.mandy=await R('#mandy .m-in img');info.mandyBox=await R('#mandy');
await p.screenshot({path:'cap/tokens_m.png'});
const hideOn=()=>p.evaluate(()=>{let s=document.getElementById('hidem');if(!s){s=document.createElement('style');s.id='hidem';document.head.appendChild(s)}s.textContent='#mandy{visibility:hidden!important}'});
const hideOff=()=>p.evaluate(()=>{const s=document.getElementById('hidem');if(s)s.textContent=''});
await hideOn();await p.waitForTimeout(400);
await p.screenshot({path:'cap/tokens.png'});
const rows=await p.$$('tbody tr');let tr=null;for(const r of rows){const t=(await r.textContent())||'';if(t.includes('$AGARTHA')&&!t.includes('0x')){tr=r;break}}
const bb=await tr.boundingBox();info.row=[bb.x,bb.y,bb.width,bb.height];
await p.mouse.move(bb.x+bb.width*.3,bb.y+bb.height/2);await p.waitForTimeout(600);await p.screenshot({path:'cap/tokens_hover.png'});
await tr.click();await p.waitForTimeout(3500);await p.mouse.move(1599,450);await p.waitForTimeout(800);
await p.screenshot({path:'cap/token.png'});
info.title=await p.evaluate(()=>[...document.querySelectorAll('h1,h2,h3')].map(h=>h.textContent.trim()).slice(0,6));
info.hdr=await p.evaluate(()=>{const o=[];document.querySelectorAll('button, a').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&r.y<160&&r.x>400&&r.x<1420)o.push([e.textContent.trim().slice(0,30),Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)])});return o});
info.ctrl=await p.evaluate(()=>{const o=[];document.querySelectorAll('button, a').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&r.y>500&&r.y<560&&r.x>400&&r.x<1420)o.push([e.textContent.trim().slice(0,40),Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)])});return o});
await hideOff();await p.waitForTimeout(400);await p.screenshot({path:'cap/token_m.png'});
require('fs').writeFileSync('cap/info.json',JSON.stringify(info,null,1));console.log(JSON.stringify(info));console.log('errs',errs);await b.close()})();
