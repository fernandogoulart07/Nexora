// helper: abre o site e passa pela intro
module.exports=async function boot(p,url){
  await p.goto(url||'http://127.0.0.1:8765/index.html');
  await p.waitForTimeout(800);
  await p.mouse.click(300,300);
  await p.waitForTimeout(900);
  for(let k=0;k<10;k++){const ok=await p.evaluate(()=>{const s=document.querySelector('#skip');if(s&&s.offsetParent){s.click();return 1}return 0});if(ok)break;await p.waitForTimeout(300)}
  await p.waitForFunction(()=>!document.querySelector('#intro')||getComputedStyle(document.querySelector('#intro')).display==='none'||document.querySelector('#intro').classList.contains('gone')||document.querySelector('#intro').hidden,null,{timeout:15000}).catch(()=>{});
  await p.waitForTimeout(2500);
};
